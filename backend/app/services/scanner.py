from __future__ import annotations

import json
import re
import socket
import ssl
from pathlib import Path
from typing import Any
from urllib.parse import urlencode, urlparse

import httpx
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.credential import Credential
from app.models.finding import Finding
from app.models.scan import Scan
from app.models.target import Target
from app.services.crawler import crawl_site
from app.services.crypto import decrypt_text
from app.services.redaction import redact_object
from app.services.severity import severity_from_score
from app.services.taxonomy import taxonomy_for


SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
SECRET_REGEX = re.compile(r"(?i)(api[_-]?key|secret|token|client_secret)")


def _cookie_header_from_storage_state(storage_state: dict[str, Any], base_url: str) -> str:
    host = urlparse(base_url).hostname or ""
    cookies = []
    for item in storage_state.get("cookies", []):
        domain = item.get("domain", "").lstrip(".")
        if domain and host.endswith(domain):
            cookies.append(f"{item['name']}={item['value']}")
    return "; ".join(cookies)


async def _tls_metadata(target: Target) -> dict[str, Any] | None:
    parsed = urlparse(target.base_url)
    if parsed.scheme != "https":
        return None
    context = ssl.create_default_context()
    with socket.create_connection((parsed.hostname, parsed.port or 443), timeout=8) as sock:
        with context.wrap_socket(sock, server_hostname=parsed.hostname) as secure_sock:
            cert = secure_sock.getpeercert()
            return {
                "version": secure_sock.version(),
                "cipher": secure_sock.cipher(),
                "subject": cert.get("subject", []),
                "issuer": cert.get("issuer", []),
                "notAfter": cert.get("notAfter"),
            }


def _build_finding(
    scan_id: int,
    category: str,
    severity_score: int,
    title: str,
    endpoint: str,
    evidence: dict[str, Any],
    remediation: str,
    impact: str,
    retest: str,
    taxonomy_code: str,
) -> Finding:
    return Finding(
        scan_id=scan_id,
        category=category,
        severity=severity_from_score(severity_score),
        title=title,
        endpoint=endpoint,
        evidence=redact_object(evidence),
        remediation=remediation,
        impact=impact,
        retest=retest,
        tags=taxonomy_for(taxonomy_code),
        false_positive=False,
    )


async def execute_scan(db: Session, scan: Scan) -> None:
    target = db.query(Target).filter(Target.id == scan.target_id).first()
    if target is None:
        raise RuntimeError(f"Target {scan.target_id} not found")

    scan.status = "running"
    scan.current_phase = "initializing"
    scan.progress = 5
    scan.started_at = scan.started_at or scan.created_at
    db.commit()

    artifact_dir = settings.scans_dir / str(scan.id)
    artifact_dir.mkdir(parents=True, exist_ok=True)

    credential: Credential | None = None
    headers = {"User-Agent": settings.user_agent}
    if scan.profile == "Authenticated Deep":
        credential = (
            db.query(Credential)
            .filter(Credential.target_id == target.id, Credential.type == "playwright-session")
            .order_by(Credential.id.desc())
            .first()
        )
        if credential is None:
            raise RuntimeError("Authenticated Deep profile requires a recorded session.")
        storage_state = json.loads(decrypt_text(credential.encrypted_blob))
        cookie_header = _cookie_header_from_storage_state(storage_state, target.base_url)
        if cookie_header:
            headers["Cookie"] = cookie_header
        scan.used_session = True
        db.commit()

    async with httpx.AsyncClient(
        headers=headers, timeout=settings.request_timeout_seconds, follow_redirects=True, verify=False
    ) as client:
        response = await client.get(target.base_url)
        discovery = await crawl_site(client, target.base_url, target.scope_rules, max_pages=20)
        scan.current_phase = "fingerprinting"
        scan.progress = 25
        db.commit()

        findings: list[Finding] = []
        pages = discovery["pages"]
        scripts = discovery["scripts"]
        forms = discovery["forms"]

        tls_info = None
        try:
            tls_info = await _tls_metadata(target)
        except Exception as exc:  # pragma: no cover - 环境差异影响较大
            tls_info = {"error": str(exc)}

        server_header = response.headers.get("server", "unknown")
        if "Strict-Transport-Security" not in response.headers and urlparse(target.base_url).scheme == "https":
            findings.append(
                _build_finding(
                    scan.id,
                    "TLS / Headers",
                    60,
                    "缺少 HSTS 响应头",
                    target.base_url,
                    {"headers": dict(response.headers), "tls": tls_info},
                    "为 HTTPS 站点启用 Strict-Transport-Security，并设定合理的 max-age 与子域策略。",
                    "浏览器可能回退到不安全连接，增加中间人攻击面。",
                    "重新请求首页并确认 HSTS 头持续返回。",
                    "missing-hsts",
                )
            )
        if "Content-Security-Policy" not in response.headers:
            findings.append(
                _build_finding(
                    scan.id,
                    "Headers",
                    52,
                    "缺少 Content-Security-Policy",
                    target.base_url,
                    {"headers": dict(response.headers)},
                    "设置默认拒绝策略，并按资源类型最小化允许源。",
                    "前端资源注入和脚本执行风险更高。",
                    "部署 CSP 后确认页面功能正常且头部生效。",
                    "weak-csp",
                )
            )
        acao = response.headers.get("Access-Control-Allow-Origin", "")
        if acao.strip() == "*":
            findings.append(
                _build_finding(
                    scan.id,
                    "CORS",
                    50,
                    "CORS 允许任意来源",
                    target.base_url,
                    {"access_control_allow_origin": acao},
                    "只允许受信任来源，并结合凭据策略最小化暴露面。",
                    "第三方页面可能读取敏感接口响应。",
                    "用非授权源复测接口，确认跨域访问被拒绝。",
                    "cors-wildcard",
                )
            )
        set_cookies = response.headers.get_list("set-cookie") if hasattr(response.headers, "get_list") else []
        for cookie in set_cookies:
            if "Secure" not in cookie or "HttpOnly" not in cookie:
                findings.append(
                    _build_finding(
                        scan.id,
                        "Cookie",
                        55,
                        "Cookie 缺少 Secure 或 HttpOnly 属性",
                        target.base_url,
                        {"set_cookie": cookie},
                        "为会话 Cookie 启用 Secure、HttpOnly，并按需补充 SameSite。",
                        "Cookie 更容易在中间人或前端脚本场景下泄露。",
                        "重新登录并检查 Set-Cookie 是否带完整安全属性。",
                        "insecure-cookie",
                    )
                )

        scan.current_phase = "content-analysis"
        scan.progress = 50
        db.commit()

        for page in pages:
            body = page["body"]
            if "<title>Index of /" in body or "Directory listing for" in body:
                findings.append(
                    _build_finding(
                        scan.id,
                        "Content Exposure",
                        48,
                        "疑似目录列表暴露",
                        page["url"],
                        {"body_excerpt": body[:500]},
                        "关闭 Web 服务器目录列表，改为返回 403 或自定义错误页。",
                        "攻击者可据此枚举文件和部署结构。",
                        "访问该目录并确认不再返回索引列表。",
                        "directory-listing",
                    )
                )
            if SECRET_REGEX.search(body):
                findings.append(
                    _build_finding(
                        scan.id,
                        "Frontend Exposure",
                        46,
                        "页面中出现疑似敏感标识符",
                        page["url"],
                        {"body_excerpt": body[:500]},
                        "将密钥移至服务端，避免在前端输出任何可复用凭据或秘密名称。",
                        "前端内容泄漏会帮助攻击者定位敏感配置与调用方式。",
                        "移除前端暴露内容后重新抓取页面确认不存在。",
                        "frontend-secrets",
                    )
                )
        for script_url in scripts[:10]:
            script_response = await client.get(script_url)
            if SECRET_REGEX.search(script_response.text):
                findings.append(
                    _build_finding(
                        scan.id,
                        "Frontend Exposure",
                        58,
                        "脚本资源中出现疑似敏感信息",
                        script_url,
                        {"script_excerpt": script_response.text[:500]},
                        "排查构建产物与环境变量注入流程，避免把内部密钥或敏感配置发布到静态资源。",
                        "攻击者可直接在浏览器端复用这些信息。",
                        "重新构建并验证静态资源不再包含敏感内容。",
                        "frontend-secrets",
                    )
                )

        scan.current_phase = "forms-and-auth"
        scan.progress = 70
        db.commit()

        if scan.used_session and "Cookie" not in headers:
            findings.append(
                _build_finding(
                    scan.id,
                    "Authentication",
                    35,
                    "已记录会话但未应用到扫描请求",
                    target.base_url,
                    {"credential_id": credential.id if credential else None},
                    "检查 storageState 内容和目标域名匹配关系，确保会话 Cookie 可被正确提取。",
                    "认证态扫描可能退化为匿名扫描，导致结果不完整。",
                    "重新录制登录态并验证扫描请求带上正确 Cookie。",
                    "session-persistence",
                )
            )

        for form in forms:
            method = form["method"].upper()
            action = form["action"]
            input_names = [item["name"] for item in form["inputs"] if item["name"]]
            if method in SAFE_METHODS and input_names:
                probe_name = next((name for name in input_names if name), None)
                if probe_name:
                    marker = "scanner-reflection-probe"
                    query = urlencode({probe_name: marker})
                    probe_url = f"{action}?{query}" if "?" not in action else f"{action}&{query}"
                    probe_response = await client.get(probe_url)
                    if marker in probe_response.text:
                        findings.append(
                            _build_finding(
                                scan.id,
                                "Input Validation",
                                65,
                                "GET 表单参数被原样反射",
                                probe_url,
                                {"form": form, "response_excerpt": probe_response.text[:500]},
                                "对用户输入进行上下文相关编码，并为反射点建立统一输出过滤。",
                                "若未来存在脚本上下文或属性上下文拼接，可能演化为 XSS。",
                                "对反射点进行编码修复后重新提交同样参数。",
                                "reflected-input",
                            )
                        )
            elif method not in SAFE_METHODS:
                findings.append(
                    _build_finding(
                        scan.id,
                        "Form Safety",
                        10,
                        "检测到非安全方法表单，已按策略跳过主动提交",
                        action,
                        {"form": form, "allowed_write_paths": target.allowed_write_paths},
                        "仅在明确授权且路径加入 allowlist 时，对可重放写操作做额外验证。",
                        "当前策略避免对业务数据造成改动，但也意味着该表单仅完成结构识别。",
                        "若需要验证，先在目标配置中最小化加入允许路径并在测试环境复测。",
                        "session-persistence",
                    )
                )

        scan.current_phase = "reporting"
        scan.progress = 90
        db.commit()

        for finding in findings:
            db.add(finding)
        db.commit()

        stats = {
            "requests": len(pages) + len(scripts) + len(forms) + 1,
            "pages": len(pages),
            "scripts": len(scripts),
            "forms": len(forms),
            "findings": len(findings),
            "severity_breakdown": {
                level: sum(1 for item in findings if item.severity == level)
                for level in ["Critical", "High", "Medium", "Low", "Info"]
            },
            "server_header": server_header,
        }
        scan.stats_json = stats
        artifact_path = artifact_dir / "artifacts.json"
        artifact_path.write_text(
            json.dumps(
                {
                    "target": target.base_url,
                    "fingerprint": {"server": server_header, "tls": tls_info},
                    "discovery": discovery,
                    "headers": dict(response.headers),
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        scan.artifact_path = str(artifact_path)
        db.commit()
