#!/usr/bin/env python
"""Tiny static server for the status dashboard: 127.0.0.1:8765, folder D:/Claude/Projects/Diary/status, Cache-Control: no-store.
Exits quietly if the port is already taken (idempotent). To open to the LAN: run with --lan (binds 0.0.0.0; not the default)."""
import sys, os, http.server, socketserver
ROOT = "D:/Claude/Projects/Diary/status"
HOST = "0.0.0.0" if "--lan" in sys.argv else "127.0.0.1"
PORT = 8765
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, max-age=0"); super().end_headers()
    def log_message(self, *a): pass
    def guess_type(self, path):
        if path.endswith(".md"): return "text/plain; charset=utf-8"
        if path.endswith(".jsonl"): return "text/plain; charset=utf-8"
        return super().guess_type(path)
class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True; allow_reuse_address = False
if __name__ == "__main__":
    try: srv = S((HOST, PORT), H)
    except OSError: sys.exit(0)
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
