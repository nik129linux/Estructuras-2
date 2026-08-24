"""
Yard backend: serves index.html and exposes the logic in yard.py as a JSON API.

Standard library only (http.server), so there is nothing to install on demo day.
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from yard import Container, sample_yard

HERE = Path(__file__).parent
PORT = 8000

yard = sample_yard()
counter = 100


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, status=200, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.reply((HERE / "index.html").read_bytes(), kind="text/html; charset=utf-8")
        elif self.path == "/api/state":
            self.reply({"ok": True, "state": yard.to_dict()})
        else:
            self.reply({"ok": False, "error": "route not found"}, 404)

    def do_POST(self):
        global yard, counter
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or "{}")
        log = []

        try:
            if self.path == "/api/unload":
                code = (body.get("code") or "").strip().upper()
                if not code:
                    counter += 1
                    code = f"MSKU{counter}"
                destination = body.get("destination") or "Panama"
                bay = int(body.get("bay", 1)) - 1
                log = [yard.unload(Container(code, destination), bay)]

            elif self.path == "/api/dispatch":
                code = (body.get("code") or "").strip().upper()
                if not code:
                    raise ValueError("Type the code of the container to dispatch")
                log = yard.dispatch(code)

            elif self.path == "/api/reset":
                yard = sample_yard()
                counter = 100
                log = ["--- yard reset ---"]

            else:
                self.reply({"ok": False, "error": "route not found"}, 404)
                return

        except (ValueError, IndexError, OverflowError, RuntimeError) as error:
            self.reply({"ok": False, "error": str(error), "state": yard.to_dict()}, 400)
            return

        self.reply({"ok": True, "log": log, "state": yard.to_dict()})

    def log_message(self, *_):
        pass  # keep the console quiet during the demo


if __name__ == "__main__":
    print(f"Container yard running at http://localhost:{PORT}  (Ctrl+C to stop)")
    HTTPServer(("localhost", PORT), Handler).serve_forever()
