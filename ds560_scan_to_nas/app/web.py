"""Page in the Home Assistant sidebar. Home Assistant handles the sign-in (ingress)."""
from __future__ import annotations

import json
import logging
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from finder import find_storage
from settings import FIELDS, problems

INGRESS = "172.30.32.2"  # only Home Assistant's own proxy may connect
PAGE = Path(__file__).with_name("page.html")
log = logging.getLogger("web")


def serve(state, ha, port: int = 8099, allowed: str = INGRESS):
    """ha provides search(), options(), phones(), save(options) and restart()."""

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
                self.json(state.snapshot())
            elif path == "/api/settings":
                self.json({"fields": FIELDS, "values": ha.options(), "phones": ha.phones(),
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
                body = json.loads(self.rfile.read(size)) if 0 < size < 20000 else {}
                if not isinstance(body, dict):
                    raise ValueError
            except ValueError:
                self.json({"error": "bad json"}, 400)
                return
            if self.path == "/api/search":
                self.json({"found": ha.search()})
            elif self.path == "/api/settings":
                current = ha.options()
                bad = problems(body, current, [f.name for f in find_storage()])
                if bad or not body:
                    self.json({"error": "invalid", "fields": bad}, 400)
                    return
                try:
                    ha.save({**current, **body})
                except (OSError, KeyError) as exc:
                    log.error("%s", exc)
                    self.json({"error": "not saved"}, 502)
                    return
                self.json({"ok": True})
                threading.Thread(target=ha.restart, daemon=True).start()
            else:
                self.json({"error": "not found"}, 404)

        def log_message(self, *_) -> None:
            pass

    server = ThreadingHTTPServer(("", port), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
