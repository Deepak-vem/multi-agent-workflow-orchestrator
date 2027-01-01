"""Stdlib HTTP API: GET /health, GET /api/info, POST /api/run.

No third-party web framework is required, so the service runs anywhere
Python 3.10+ runs. Swap this adapter for FastAPI/Flask behind the same
service layer when you need OpenAPI, auth, or async throughput.
"""
from __future__ import annotations
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from .config import Settings
from .logging_config import get_logger
from .service import ValidationError, run_payload

logger = get_logger(__name__)
SERVICE_NAME = "multi-agent-workflow-orchestrator"
VERSION = "1.0.0"

def health() -> dict[str, Any]:
    return {"status": "ok", "service": SERVICE_NAME, "version": VERSION}

def make_handler(settings: Settings):
    class Handler(BaseHTTPRequestHandler):
        server_version = SERVICE_NAME + "/" + VERSION
        def log_message(self, format, *args):  # noqa: A002 - stdlib signature
            logger.info("http_request", extra={"path": self.path, "method": self.command})
        def _send(self, status: int, payload: dict) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def do_GET(self):  # noqa: N802 - stdlib naming
            if self.path in ("/health", "/"):
                self._send(200, health())
            elif self.path == "/api/info":
                self._send(200, {"service": SERVICE_NAME, "version": VERSION,
                                   "endpoints": ["GET /health", "GET /api/info", "POST /api/run"]})
            else:
                self._send(404, {"ok": False, "error": "not_found", "path": self.path})
        def do_POST(self):  # noqa: N802 - stdlib naming
            if self.path != "/api/run":
                self._send(404, {"ok": False, "error": "not_found", "path": self.path}); return
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                self._send(400, {"ok": False, "error": "invalid_content_length"}); return
            if length > settings.max_payload_bytes:
                self._send(413, {"ok": False, "error": "payload_too_large"}); return
            try:
                payload = json.loads(self.rfile.read(length) or b"{}")
                result = run_payload(payload)
            except (json.JSONDecodeError, UnicodeDecodeError):
                self._send(400, {"ok": False, "error": "invalid_json"}); return
            except ValidationError as exc:
                self._send(400, {"ok": False, "error": "validation_error", "detail": str(exc)}); return
            except Exception:  # pragma: no cover - defensive
                logger.exception("unhandled_error")
                self._send(500, {"ok": False, "error": "internal_error"}); return
            self._send(200, {"ok": True, "result": result})
    return Handler

def serve(settings: Settings | None = None) -> None:
    settings = (settings or Settings.from_env()).validate()
    server = ThreadingHTTPServer((settings.host, settings.port), make_handler(settings))
    logger.info("serving", extra={"host": settings.host, "port": settings.port})
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("shutdown")
    finally:
        server.server_close()
