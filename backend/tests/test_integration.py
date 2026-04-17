from __future__ import annotations

import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

os.environ["INLINE_JOBS"] = "true"

from app.core.config import settings
from app.db.session import Base, engine
from app.main import app


class DemoHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        if self.path.startswith("/app.js"):
            self.send_response(200)
            self.send_header("Content-Type", "application/javascript")
            self.end_headers()
            self.wfile.write(b"const api_key='SECRET_TOKEN';")
            return
        body = """
        <html>
          <head><title>Index of /</title></head>
          <body>
            <a href="/admin">Admin</a>
            <script src="/app.js"></script>
            <form action="/search" method="get">
              <input name="q" type="text" />
            </form>
            <form action="/submit" method="post">
              <input name="name" type="text" />
            </form>
          </body>
        </html>
        """
        if self.path.startswith("/search"):
            body = f"<html><body>{self.path}</body></html>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Set-Cookie", "sessionid=abc123; Path=/")
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def do_POST(self) -> None:  # noqa: N802
        self.send_response(500)
        self.end_headers()

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return


@pytest.fixture(autouse=True)
def clean_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def demo_server():
    server = HTTPServer(("127.0.0.1", 0), DemoHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    thread.join()


def test_scan_flow_and_reports(demo_server: str) -> None:
    settings.inline_jobs = True
    output_root = Path("backend/.test_output")
    output_root.mkdir(parents=True, exist_ok=True)
    settings.reports_dir = output_root / "reports"
    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    settings.scans_dir = output_root / "scans"
    settings.scans_dir.mkdir(parents=True, exist_ok=True)
    client = TestClient(app)

    target = client.post(
        "/api/targets",
        json={
            "name": "demo",
            "base_url": demo_server,
            "scope_rules": ["/"],
            "rate_limit": 5,
            "auth_mode": "session",
            "allowed_write_paths": [],
        },
    ).json()

    session = client.post(
        f"/api/targets/{target['id']}/credentials/session",
        json={
            "label": "default",
            "storage_state": {
                "cookies": [{"name": "sessionid", "value": "abc123", "domain": "127.0.0.1"}],
                "origins": [],
            },
            "interactive": False,
        },
    )
    assert session.status_code == 200

    scan = client.post(
        "/api/scans",
        json={"target_id": target["id"], "profile": "Authenticated Deep", "locale": "zh-CN"},
    )
    assert scan.status_code == 200
    scan_id = scan.json()["id"]

    detail = client.get(f"/api/scans/{scan_id}")
    assert detail.status_code == 200
    assert detail.json()["status"] == "completed"

    findings = client.get(f"/api/scans/{scan_id}/findings")
    assert findings.status_code == 200
    payload = findings.json()
    assert any(item["category"] == "Form Safety" for item in payload)
    assert any(item["category"] == "Frontend Exposure" for item in payload)

    finding_id = payload[0]["id"]
    flagged = client.post(f"/api/findings/{finding_id}/false-positive", json={"false_positive": True})
    assert flagged.status_code == 200
    assert flagged.json()["false_positive"] is True

    html_report = client.get(f"/api/reports/{scan_id}.html")
    pdf_report = client.get(f"/api/reports/{scan_id}.pdf")
    assert html_report.status_code == 200
    assert pdf_report.status_code == 200
