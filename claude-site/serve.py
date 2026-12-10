#!/usr/bin/env python3
"""Static server for the mirrored claudencd.lovable.app build.

- Serves files from this directory.
- SPA fallback: any unknown path returns index.html (the app uses client routing).
- /__l5e/* (Lovable analytics beacon) returns 204 so the console stays clean.
- /api/crax/*  ->  https://gpt.crax.lol/*   (CraxGPT provider proxy)

The CraxGPT endpoint sits behind Cloudflare and rejects bare browser fetches
(no matching UA/TLS). Proxying it server-side keeps the API key in the normal
`Authorization: Bearer` flow while looking like a browser request upstream.
SSE is streamed through unbuffered so token-by-token output still works.
"""
import os
import sys
import ssl
import http.client
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("PORT", "8000"))

CRAX_PREFIX = "/api/crax"
CRAX_BASE = os.environ.get("CRAX_BASE", "https://gpt.crax.lol")
CRAX_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
HOP = {
    "connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
    "te", "trailers", "transfer-encoding", "upgrade", "content-encoding",
    "content-length", "set-cookie",
}


class Handler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    # ── routing ────────────────────────────────────────────────────────────
    def do_GET(self):
        if self.path.startswith("/__l5e/"):
            self.send_response(204)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if self.path.startswith(CRAX_PREFIX):
            return self.proxy_crax("GET")
        path = self.translate_path(self.path.split("?")[0])
        if not os.path.exists(path):
            self.path = "/index.html"  # client-side route -> SPA
        return super().do_GET()

    def do_POST(self):
        if self.path.startswith(CRAX_PREFIX):
            return self.proxy_crax("POST")
        self.send_error(405)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Allow", "GET, POST, OPTIONS")
        self.send_header("Content-Length", "0")
        self.end_headers()

    # ── craxgpt proxy ──────────────────────────────────────────────────────
    def proxy_crax(self, method):
        rest = self.path[len(CRAX_PREFIX):] or "/"
        base = urllib.parse.urlsplit(CRAX_BASE)
        body = None
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            body = self.rfile.read(length)

        headers = {
            "Host": base.netloc,
            "User-Agent": CRAX_UA,
            "Accept": self.headers.get("Accept") or "*/*",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "identity",
            "Origin": "%s://%s" % (base.scheme, base.netloc),
            "Referer": "%s://%s/" % (base.scheme, base.netloc),
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin",
        }
        if self.headers.get("Authorization"):
            headers["Authorization"] = self.headers["Authorization"]
        if body is not None:
            headers["Content-Type"] = (
                self.headers.get("Content-Type") or "application/json"
            )
            headers["Content-Length"] = str(len(body))

        conn = None
        try:
            ctx = ssl.create_default_context()
            conn = http.client.HTTPSConnection(
                base.netloc, timeout=300, context=ctx
            )
            conn.request(method, base.path.rstrip("/") + rest, body=body,
                         headers=headers)
            resp = conn.getresponse()

            self.send_response(resp.status)
            for k, v in resp.getheaders():
                if k.lower() in HOP:
                    continue
                self.send_header(k, v)
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Accel-Buffering", "no")
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True

            while True:
                chunk = resp.read1(4096) if hasattr(resp, "read1") else resp.read(4096)
                if not chunk:
                    break
                self.wfile.write(chunk)
                self.wfile.flush()
        except Exception as exc:  # upstream unreachable / TLS blocked
            sys.stderr.write("crax proxy error: %r\n" % (exc,))
            msg = (
                '{"error":{"message":"Could not reach CraxGPT (%s). '
                'Check the key and try again."}}' % str(exc).replace('"', "'")[:160]
            ).encode()
            if not self.wfile.closed:
                try:
                    self.send_response(502)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(msg)))
                    self.end_headers()
                    self.wfile.write(msg)
                except Exception:
                    pass
        finally:
            if conn is not None:
                conn.close()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


if __name__ == "__main__":
    ThreadingHTTPServer.allow_reuse_address = True
    httpd = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"serving {ROOT} on http://0.0.0.0:{PORT}", flush=True)
    httpd.serve_forever()
