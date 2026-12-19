#!/usr/bin/env python3
"""Tiny local server for the Pose Editor.

It serves index.html on 127.0.0.1 and lets the page save files into this folder:
  projects/     project files (.json), including _autosave.json
  exports/      exported PNG pose maps and OpenPose JSON
  backgrounds/  background photos you load into the editor

Standard library only. Stop it with Ctrl+C.
"""
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import time
import webbrowser
from urllib.parse import urlparse, parse_qs

ROOT = os.path.dirname(os.path.abspath(__file__))
KINDS = {
    "projects": (".json",),
    "exports": (".png", ".json"),
    "backgrounds": (".png", ".jpg", ".jpeg", ".webp", ".gif"),
}
MAX_BYTES = 200 * 1024 * 1024
PORT_START = 8765

for kind in KINDS:
    os.makedirs(os.path.join(ROOT, kind), exist_ok=True)


def clean_name(name, allowed_ext):
    name = os.path.basename(name or "")
    stem, ext = os.path.splitext(name)
    ext = ext.lower()
    if ext not in allowed_ext:
        return None
    stem = re.sub(r"[^A-Za-z0-9 ._-]", "_", stem).strip(" .")[:80] or "file"
    return stem + ext


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    # never cache: the page and the saved files change while you work
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        if "/api/" not in (self.path or ""):
            sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def reply(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def same_origin(self):
        origin = self.headers.get("Origin")
        if origin and urlparse(origin).netloc != self.headers.get("Host"):
            return False
        return self.headers.get("X-Pose-Editor") == "1"

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/api/ping":
            return self.reply(200, {"ok": True, "root": ROOT})
        if url.path == "/api/list":
            kind = parse_qs(url.query).get("kind", ["projects"])[0]
            if kind not in KINDS:
                return self.reply(400, {"ok": False, "error": "unknown kind"})
            folder = os.path.join(ROOT, kind)
            items = []
            for f in os.listdir(folder):
                p = os.path.join(folder, f)
                if os.path.isfile(p) and f.lower().endswith(KINDS[kind]):
                    st = os.stat(p)
                    items.append({"name": f, "size": st.st_size, "mtime": st.st_mtime})
            items.sort(key=lambda i: i["mtime"], reverse=True)
            return self.reply(200, {"ok": True, "items": items})
        return super().do_GET()

    def do_POST(self):
        url = urlparse(self.path)
        if url.path != "/api/save":
            return self.reply(404, {"ok": False, "error": "not found"})
        if not self.same_origin():
            return self.reply(403, {"ok": False, "error": "forbidden"})
        q = parse_qs(url.query)
        kind = q.get("kind", [""])[0]
        if kind not in KINDS:
            return self.reply(400, {"ok": False, "error": "unknown kind"})
        name = clean_name(q.get("name", [""])[0], KINDS[kind])
        if not name:
            return self.reply(400, {"ok": False, "error": "bad file name or type"})
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > MAX_BYTES:
            return self.reply(400, {"ok": False, "error": "bad size"})
        body = self.rfile.read(length)
        folder = os.path.join(ROOT, kind)
        path = os.path.join(folder, name)
        if kind != "projects":  # never overwrite exports or photos
            stem, ext = os.path.splitext(name)
            n = 1
            while os.path.exists(path):
                path = os.path.join(folder, "%s-%d%s" % (stem, n, ext))
                n += 1
        tmp = path + ".tmp"
        with open(tmp, "wb") as fh:
            fh.write(body)
        os.replace(tmp, path)
        rel = "%s/%s" % (kind, os.path.basename(path))
        if "_autosave" not in rel:
            sys.stderr.write("saved %s (%d KB)\n" % (rel, len(body) // 1024))
        return self.reply(200, {"ok": True, "path": rel, "name": os.path.basename(path)})


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    for port in range(PORT_START, PORT_START + 11):
        try:
            httpd = Server(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    else:
        sys.exit("No free port between %d and %d." % (PORT_START, PORT_START + 10))
    url = "http://127.0.0.1:%d/index.html" % port
    print("Pose Editor is running at %s" % url)
    print("Saving into: %s" % ROOT)
    print("Press Ctrl+C (or close this window) to stop.")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
