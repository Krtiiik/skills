#!/usr/bin/env python3
"""Local page server for grilling rounds. Python standard library only.

Usage:
  grill_server.py serve <session-dir> [--no-open]   run the server (run it in the background)
  grill_server.py wait  <session-dir> <round>       block until that round is answered, print the answers
  grill_server.py stale <session-dir>               mark the current round as answered in the chat
  grill_server.py stop  <session-dir>               stop the server

Claude writes round-<n>.md files into the session dir. The page always shows
the highest round. Answers are written to answers-<n>.json.
"""

import json
import os
import re
import sys
import time
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PAGE = Path(__file__).resolve().parent.parent / "assets" / "page.html"
ROUND_RE = re.compile(r"^round-(\d+)\.md$")
TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
         ".svg": "image/svg+xml", ".webp": "image/webp", ".html": "text/html; charset=utf-8",
         ".md": "text/markdown; charset=utf-8", ".json": "application/json", ".txt": "text/plain; charset=utf-8"}


def rounds(d: Path) -> list[int]:
    return sorted(int(m.group(1)) for f in d.iterdir() if (m := ROUND_RE.match(f.name)))


def read_json(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def write_atomic(p: Path, text: str) -> None:
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, p)


def state(d: Path) -> dict:
    ns = rounds(d)
    items = [{"n": n,
              "markdown": (d / f"round-{n}.md").read_text(encoding="utf-8"),
              "answers": read_json(d / f"answers-{n}.json"),
              "stale": (d / f"stale-{n}").exists()} for n in ns]
    return {"current": items[-1] if items else None, "history": items[:-1]}


def make_handler(d: Path, server_box: list):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, code: int, body: bytes, ctype: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def send_json(self, code: int, obj) -> None:
            self.send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json")

        def do_GET(self):
            path = self.path.split("?", 1)[0]
            if path in ("/", "/index.html"):
                return self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            if path == "/api/state":
                return self.send_json(200, state(d))
            # Static files (images, drawings) from the session dir only.
            rel = urllib.request.url2pathname(path.lstrip("/"))
            target = (d / rel).resolve()
            if target.is_file() and target.is_relative_to(d) and not target.name.startswith("answers-"):
                return self.send(200, target.read_bytes(), TYPES.get(target.suffix.lower(), "application/octet-stream"))
            self.send(404, b"not found", "text/plain")

        def do_POST(self):
            length = int(self.headers.get("Content-Length") or 0)
            try:
                body = json.loads(self.rfile.read(length) or b"{}")
            except ValueError:
                return self.send_json(400, {"error": "bad json"})
            if self.path == "/api/answers":
                ns = rounds(d)
                n = body.get("round")
                if not ns or n != ns[-1]:
                    return self.send_json(409, {"error": "not the current round"})
                out = d / f"answers-{n}.json"
                if out.exists() or (d / f"stale-{n}").exists():
                    return self.send_json(409, {"error": "round already closed"})
                write_atomic(out, json.dumps(body, ensure_ascii=False, indent=2))
                return self.send_json(200, {"ok": True})
            if self.path == "/api/shutdown":
                self.send_json(200, {"ok": True})
                server_box[0].shutdown_flag = True
                return None
            self.send_json(404, {"error": "not found"})

    return Handler


def serve(d: Path, open_browser: bool) -> None:
    d.mkdir(parents=True, exist_ok=True)
    info = read_json(d / "server.json")
    if info and ping(info["url"]):
        print(f"Already running: {info['url']}")
        return
    box: list = [None]
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(d, box))
    httpd.shutdown_flag = False
    httpd.timeout = 0.5
    box[0] = httpd
    url = f"http://127.0.0.1:{httpd.server_address[1]}/"
    write_atomic(d / "server.json", json.dumps({"url": url, "pid": os.getpid()}))
    print(f"Grilling page: {url}", flush=True)
    if open_browser:
        webbrowser.open(url)
    try:
        while not httpd.shutdown_flag:
            httpd.handle_request()
    finally:
        httpd.server_close()
        (d / "server.json").unlink(missing_ok=True)
        print("Server stopped.", flush=True)


def ping(url: str) -> bool:
    try:
        with urllib.request.urlopen(url + "api/state", timeout=2):
            return True
    except OSError:
        return False


def wait(d: Path, n: int) -> None:
    out = d / f"answers-{n}.json"
    while True:
        if out.exists():
            print(out.read_text(encoding="utf-8"))
            return
        if (d / f"stale-{n}").exists() or any(m > n for m in rounds(d)):
            print(json.dumps({"round": n, "superseded": True}))
            return
        if not (d / "server.json").exists():
            print(json.dumps({"round": n, "stopped": True}))
            return
        time.sleep(0.5)


def stale(d: Path) -> None:
    ns = rounds(d)
    if ns and not (d / f"answers-{ns[-1]}.json").exists():
        (d / f"stale-{ns[-1]}").write_text("", encoding="utf-8")
        print(f"Round {ns[-1]} marked as answered in the chat.")


def stop(d: Path) -> None:
    info = read_json(d / "server.json")
    if not info:
        print("Not running.")
        return
    req = urllib.request.Request(info["url"] + "api/shutdown", data=b"{}", method="POST")
    try:
        urllib.request.urlopen(req, timeout=5).read()
        print("Stopped.")
    except OSError:
        (d / "server.json").unlink(missing_ok=True)
        print("Server did not answer; removed server.json.")


def main(argv: list[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(argv) < 2 or argv[0] not in ("serve", "wait", "stale", "stop"):
        print(__doc__)
        return 2
    d = Path(argv[1]).resolve()
    if argv[0] == "serve":
        serve(d, "--no-open" not in argv)
    elif argv[0] == "wait":
        if len(argv) < 3:
            print(__doc__)
            return 2
        wait(d, int(argv[2]))
    elif argv[0] == "stale":
        stale(d)
    else:
        stop(d)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
