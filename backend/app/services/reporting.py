from __future__ import annotations

from collections import Counter
from pathlib import Path

from fastapi.templating import Jinja2Templates
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from app.core.config import ROOT_DIR, settings
from app.models.finding import Finding
from app.models.scan import Scan
from app.models.target import Target


templates = Jinja2Templates(directory=str(ROOT_DIR / "app" / "templates"))


TRANSLATIONS = {
    "zh-CN": {
        "title": "授权 Web 安全扫描报告",
        "summary": "风险摘要",
        "findings": "漏洞详情",
        "remediation": "修复建议",
        "retest": "复测建议",
        "scan_profile": "扫描配置",
        "generated_at": "生成时间",
        "target": "目标",
    },
    "en-US": {
        "title": "Authorized Web Security Scan Report",
        "summary": "Risk Summary",
        "findings": "Findings",
        "remediation": "Remediation",
        "retest": "Retest",
        "scan_profile": "Profile",
        "generated_at": "Generated At",
        "target": "Target",
    },
}


def _report_context(db: Session, scan: Scan, locale: str) -> dict:
    target = db.query(Target).filter(Target.id == scan.target_id).first()
    findings = db.query(Finding).filter(Finding.scan_id == scan.id).all()
    counts = Counter(item.severity for item in findings)
    return {
        "scan": scan,
        "target": target,
        "findings": findings,
        "counts": counts,
        "strings": TRANSLATIONS.get(locale, TRANSLATIONS["zh-CN"]),
    }


def render_html_report(db: Session, scan: Scan, locale: str | None = None) -> Path:
    report_locale = locale or scan.locale or settings.default_locale
    context = _report_context(db, scan, report_locale)
    html = templates.get_template("report.html").render(**context)
    output_path = settings.reports_dir / f"{scan.id}.html"
    output_path.write_text(html, encoding="utf-8")
    scan.report_html_path = str(output_path)
    db.commit()
    return output_path


def render_pdf_report(db: Session, scan: Scan, locale: str | None = None) -> Path:
    report_locale = locale or scan.locale or settings.default_locale
    context = _report_context(db, scan, report_locale)
    output_path = settings.reports_dir / f"{scan.id}.pdf"
    pdf = canvas.Canvas(str(output_path), pagesize=A4)
    width, height = A4
    y = height - 40
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(40, y, context["strings"]["title"])
    y -= 24
    pdf.setFont("Helvetica", 10)
    pdf.drawString(40, y, f"{context['strings']['target']}: {context['target'].base_url}")
    y -= 16
    pdf.drawString(40, y, f"{context['strings']['scan_profile']}: {scan.profile}")
    y -= 16
    pdf.drawString(40, y, f"{context['strings']['summary']}: {dict(context['counts'])}")
    y -= 24
    for finding in context["findings"]:
        if y < 100:
            pdf.showPage()
            y = height - 40
        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(40, y, f"[{finding.severity}] {finding.title}")
        y -= 14
        pdf.setFont("Helvetica", 9)
        for line in [finding.endpoint, finding.remediation[:100], finding.retest[:100]]:
            pdf.drawString(50, y, line[:100])
            y -= 12
        y -= 8
    pdf.save()
    scan.report_pdf_path = str(output_path)
    db.commit()
    return output_path
