"""Page in the Home Assistant sidebar. Home Assistant handles the sign-in (ingress)."""
from __future__ import annotations

import ipaddress
import json
import logging
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from finder import AUTO, find_storage

INGRESS = "172.30.32.2"  # only Home Assistant's own proxy may connect
PAGE = Path(__file__).with_name("page.html")
log = logging.getLogger("web")


def valid_choice(scanner: str, folder: str, storages: list[str], current: str) -> bool:
    if scanner not in AUTO:
        try:
            ipaddress.IPv4Address(scanner)
        except ValueError:
            return False
    return folder in AUTO or folder in storages or folder == current


def serve(state, opt: dict, search, apply, port: int = 8099, allowed: str = INGRESS):
    """search() -> list of scanner addresses. apply(changes) saves settings and restarts."""

    class Handler(BaseHTTPRequestHandler):
        def reply(self, body: bytes, kind: str = "application/json", code: int = 200) -> None:
            self.send_response(code)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def json(self, data, code: int = 200) -> None:
            self.reply(json.dumps(data, ensure_ascii=False).encode(), code=code)

        def blocked(self) -> bool:
            if self.client_address[0] != allowed:
                self.json({"error": "forbidden"}, 403)
                return True
            return False

        def do_GET(self) -> None:
            if self.blocked():
                return
            path = self.path.split("?")[0].rstrip("/")
            if path == "":
                self.reply(PAGE.read_bytes(), "text/html")
            elif path == "/api/status":
                self.json({**state.snapshot(), "test_mode": opt["test_mode"],
                           "language": opt["log_language"],
                           "scanner_setting": opt["scanner_setting"],
                           "folder_setting": opt["output_dir"],
                           "storages": [f.name for f in find_storage()]})
            else:
                self.json({"error": "not found"}, 404)

        def do_POST(self) -> None:
            if self.blocked():
                return
            # Browsers cannot send this content type across sites without asking first.
            if self.headers.get_content_type() != "application/json":
                self.json({"error": "json only"}, 415)
                return
            try:
                size = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(size)) if 0 < size < 5000 else {}
            except ValueError:
                self.json({"error": "bad json"}, 400)
                return
            if self.path == "/api/search":
                self.json({"found": search()})
            elif self.path == "/api/settings":
                scanner = str(body.get("scanner_host", "auto")).strip()
                folder = str(body.get("output_dir", "auto")).strip()
                if not valid_choice(scanner, folder, [f.name for f in find_storage()],
                                    opt["output_dir"]):
                    self.json({"error": "invalid"}, 400)
                    return
                self.json({"ok": True})
                threading.Thread(target=apply, daemon=True,
                                 args=({"scanner_host": scanner, "output_dir": folder},)).start()
            else:
                self.json({"error": "not found"}, 404)

        def log_message(self, *_) -> None:
            pass

    server = ThreadingHTTPServer(("", port), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
