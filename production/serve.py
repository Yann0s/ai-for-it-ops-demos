#!/usr/bin/env python3
"""Serveur statique minimal avec support Range (lecture/seek des MP4).

Usage : python3 serve.py [bind] [port]   (defaut : 127.0.0.1 8099)
ROOT = le dossier du script : lancer depuis production/renders/.
"""
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
BIND = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8099

MIME = {".mp4": "video/mp4", ".html": "text/html; charset=utf-8",
        ".png": "image/png", ".json": "application/json",
        ".jpg": "image/jpeg", ".md": "text/markdown"}


class H(BaseHTTPRequestHandler):
    def _send_file(self, path, head_only=False):
        size = os.path.getsize(path)
        ctype = MIME.get(os.path.splitext(path)[1], "application/octet-stream")
        rng = self.headers.get("Range")
        start, end = 0, size - 1
        code = 200
        if rng:
            import re
            m = re.match(r"bytes=(\d*)-(\d*)", rng)
            if m:
                start = int(m.group(1) or 0)
                end = int(m.group(2)) if m.group(2) else size - 1
                code = 206
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        if code == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        if head_only:
            return
        with open(path, "rb") as f:
            f.seek(start)
            left = end - start + 1
            while left > 0:
                chunk = f.read(min(65536, left))
                if not chunk:
                    break
                self.wfile.write(chunk)
                left -= len(chunk)

    def do_GET(self):
        self._route(head_only=False)

    def do_HEAD(self):
        self._route(head_only=True)

    def _route(self, head_only):
        p = self.path.split("?")[0]
        if p == "/":
            p = "/index.html"
        full = os.path.normpath(os.path.join(ROOT, p.lstrip("/")))
        if not full.startswith(ROOT) or not os.path.isfile(full):
            self.send_error(404)
            return
        try:
            self._send_file(full, head_only)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"serving {ROOT} on http://{BIND}:{PORT}", flush=True)
    ThreadingHTTPServer((BIND, PORT), H).serve_forever()
