#!/usr/bin/env python3
"""The runbook editor server: static app, JSON model, change events and edit commands, on 127.0.0.1 only.

Nothing is generated or written except through runbooks_cmd. It restarts itself when its own Python changes.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import runbooks as rb  # noqa: E402
import behaviors  # noqa: E402
import comments  # noqa: E402
import proposal  # noqa: E402

import context_map  # noqa: E402
import runbooks_cmd as cmd  # noqa: E402

WRITES, WRITES_LOCK = [0], threading.Lock()  # edits in flight
PREVIEW_BEHAVIORS = {}  # the last preview's behaviors: (folder, when, body)

APP = HERE / "app"
KINDS = {".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".webmanifest": "application/manifest+json", ".svg": "image/svg+xml"}
FENCES = {"recipe": "gates", "prompt": "csvs", "flow": "flows"}


def prose(text):
    """The method's own paragraphs: not its trigger, done line or hand-off lines, which have their own fields."""
    keep = [p for p in re.split(r"\n\s*\n", text) if p.strip() and not re.match(r"\W*(Trigger|Done when)\b|(Hands to|Helpers?:)", p, re.I)]
    return "\n\n".join(keep)


def model(root):
    files = [rb.parse(p, p.relative_to(root).as_posix()) for p in rb.sources(root)]
    known = [f"{f['slug']}--{m['slug']}" for f in files for m in f["methods"]]
    books = []
    for f in files:
        methods = []
        for m in f["methods"]:
            own = f"{f['slug']}--{m['slug']}"
            methods.append({"key": own, "name": m["name"], "trigger": m["trigger"], "done": m["done"], "missing": m["missing"], "text": prose(m["prose_text"]),
                            **{k: "\n\n".join(b for b, _ in m[v]) for k, v in FENCES.items()},
                            "links": sorted({t for _, u in m["links"] if (t := rb.target_key(u, known)) and t != own})})
        books.append({"key": f["slug"], "title": f["title"], "file": f["file"], "rev": rb.rev(root / f["file"]), "methods": methods})
    h = cmd.history(root)
    return {"runbooks": books, "layout": rb.read_layout(root), "docs": list(docs(root).values()),
            "undo": len(h["undo"]), "redo": len(h["redo"])}


def docs(root):
    """The specs and skill files that are not suite runbooks: readable in the editor, never written by it."""
    found = [*root.glob("context/*.md"), *root.glob("*.md"), *root.glob("skills/*/SKILL.md"), *root.glob("skills/suite/*/SKILL.md"),
             *root.glob("skills/suite/*/SPEC.md"), *root.glob("skills/suite/determdinistic/recipys.md")]
    out = {}
    for p in sorted(set(found)):
        rel = p.relative_to(root).as_posix()
        skill = p.name == "SKILL.md" or p.name == "recipys.md"
        out[rel] = {"path": rel, "kind": "skill" if skill else "spec", "name": p.parent.name if p.name == "SKILL.md" else p.stem}
    return out


def stamp(paths):
    out = []
    for p in paths:
        try:
            s = p.stat()
            out.append(f"{p.name}:{s.st_mtime_ns}:{s.st_size}")
        except OSError:
            pass
    return hashlib.sha1("|".join(out).encode()).hexdigest()[:16]  # the same files give the same stamp after a restart


def state(root):
    """What the page watches: `data` is the runbooks and layout, `app` is the page's own files."""
    logs = [*root.glob(".bigbang/*.jsonl"), *root.glob(".bigbang/gates/*/*.jsonl"), *Path.home().glob(".claude/gates/*/*.jsonl")]
    app = sorted(APP.iterdir())
    return {"data": stamp([*rb.sources(root), root / rb.LAYOUT, root / "rail/styles.csv", root / "GLOSSARY.md", root / "context/coverage.csv", root / "context/contracts.md"]),
            "behaviors": stamp([root / "context/behaviors.csv", *[root / f"context/{n}.csv" for n in ("architecture", "domains", "team", "blocks", "casts")], *sorted(root.glob("skills/kit/domains/*.toml")), *sorted(logs), *sorted(root.glob("context/comments/*.jsonl"))]),
            "app": stamp([p for p in app if p.suffix != ".css"]), "css": stamp([p for p in app if p.suffix == ".css"])}


def make_server(root, port=0, host="127.0.0.1"):
    root = Path(root).resolve()

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def reply(self, code, body=b"", kind="text/plain"):
            self.send_response(code)
            self.send_header("content-type", kind + "; charset=utf-8")
            self.send_header("content-length", str(len(body)))
            self.send_header("cache-control", "no-cache")
            self.end_headers()
            self.wfile.write(body)

        def send_json(self, value):
            self.reply(200, json.dumps(value).encode(), "application/json")

        def local(self):
            return self.headers.get("Host", "") in (f"127.0.0.1:{srv.server_port}", f"localhost:{srv.server_port}")

        def asset(self, folder, name):
            path = folder / name
            if "/" in name or name.startswith(".") or path.suffix not in KINDS or not path.is_file():
                return self.reply(404, b"not found")
            self.reply(200, path.read_bytes(), KINDS[path.suffix])

        def events(self):
            self.send_response(200)
            self.send_header("content-type", "text/event-stream")
            self.send_header("cache-control", "no-cache")
            self.end_headers()
            seen, beat = None, time.monotonic()
            try:
                while not srv.stopping.is_set():
                    now = state(root)
                    if now != seen:
                        seen = now
                        self.wfile.write(f"data: {json.dumps(now)}\n\n".encode())
                        self.wfile.flush()
                    elif time.monotonic() - beat > 15:
                        beat = time.monotonic()
                        self.wfile.write(b": still here\n\n")
                        self.wfile.flush()
                    srv.stopping.wait(0.4)
            except OSError:
                pass

        def do_GET(self):
            if not self.local():
                return self.reply(403, b"host not allowed")
            path = self.path.split("?")[0]
            if path == "/":
                return self.asset(APP, "index.html")
            if path == "/sw.js":
                return self.asset(APP, "sw.js")
            if path.startswith("/app/"):
                return self.asset(APP, path[5:])
            if path.startswith("/blockly/"):
                return self.asset(rb.VENDOR, path[9:])
            if path == "/model":
                return self.send_json(model(root))
            if path == "/proposal":
                waiting = proposal.pending(root)
                return self.send_json({"pending": waiting and {"note": waiting["note"], "steps": len(waiting["steps"]), "ts": waiting["ts"], "stale": proposal.stale(root)}})
            if path in ("/proposal/model", "/proposal/behaviors"):
                try:
                    folder = proposal.preview(root)
                except ValueError as e:
                    return self.reply(409, str(e).encode())
                if path.endswith("model"):
                    return self.send_json(model(folder))
                hit = PREVIEW_BEHAVIORS.get("hit")
                if hit and hit[0] == folder and time.time() - hit[1] < 8:  # the board polls this; two full builds per poll kept After slow to leave
                    return self.send_json(hit[2])
                seen = {b["id"]: b for b in behaviors.build(root)["behaviors"]}  # repo counts are read beside the real checkout
                out = behaviors.build(folder)
                for b in out["behaviors"]:
                    if "repos" in b:
                        b["repos"] = seen.get(b["id"], {}).get("repos", [])
                PREVIEW_BEHAVIORS["hit"] = (folder, time.time(), out)
                return self.send_json(out)
            if path == "/agent":
                return self.send_json(comments.status(root))
            if path == "/comments":
                return self.send_json(comments.open_(root))
            if path == "/behaviors":
                return self.send_json(behaviors.build(root))
            if path == "/context":
                return self.send_json(context_map.build(root))
            if path == "/doc":
                rel = parse_qs(urlsplit(self.path).query).get("path", [""])[0]
                if rel not in docs(root):  # only a listed file, never a path the caller made up
                    return self.reply(404, b"not found")
                return self.reply(200, (root / rel).read_bytes(), "text/plain")
            if path == "/events":
                return self.events()
            self.reply(404, b"not found")

        def do_POST(self):  # counted, so a restart for new code never cuts an edit in half
            with WRITES_LOCK:
                WRITES[0] += 1
            try:
                return self._post()
            finally:
                with WRITES_LOCK:
                    WRITES[0] -= 1

        def _post(self):
            origin = self.headers.get("Origin", "")
            if self.path != "/cmd" or not self.local() or origin not in (f"http://127.0.0.1:{srv.server_port}", f"http://localhost:{srv.server_port}"):
                return self.reply(403, b"origin not allowed")
            size = int(self.headers.get("content-length") or 0)
            if size > 65536:
                return self.reply(413, b"over 64 KB")
            try:
                req = json.loads(self.rfile.read(size))
                name, args, base = str(req["cmd"]), dict(req.get("args") or {}), dict(req.get("base") or {})
            except (ValueError, KeyError, TypeError):
                return self.reply(400, b"cmd, args and base")
            if name in ("accept_proposal", "reject_proposal"):
                out = proposal.accept(root) if name == "accept_proposal" else (proposal.reject(root) or {"ok": True, "reason": ""})
            elif name in ("comment", "resolve_comment", "restore_comment", "send_to_agent"):  # comments are the author's own append-only file, not an undo step
                try:
                    if name == "send_to_agent":
                        comments.send(root)
                    elif name == "comment":
                        comments.add(root, "owner", args["target"], args["text"], args.get("at"), args.get("also"))
                    elif name == "restore_comment":
                        comments.restore(root, "owner", args["id"])
                    else:
                        comments.resolve(root, "owner", args["id"])
                    out = {"ok": True, "reason": ""}
                except (KeyError, ValueError) as e:
                    out = {"ok": False, "reason": str(e)}
            elif req.get("amend"):  # your edit while looking at After joins the proposal
                out = proposal.amend(root, name, args)
            else:
                out = cmd.run(root, name, args, base)
            self.send_json({**out, "model": model(root)})

    class Server(ThreadingHTTPServer):
        daemon_threads = True
        stopping = threading.Event()

        def shutdown(self):
            self.stopping.set()
            super().shutdown()

    srv = Server((host, port), H)
    return srv


def restart_on_change():
    def watched():
        return stamp(sorted(HERE.glob("*.py")))
    first = watched()
    while True:
        time.sleep(0.8)
        if watched() != first:
            for _ in range(50):  # new code waits for the edits in flight, up to 5 seconds
                if not WRITES[0]:
                    break
                time.sleep(0.1)
            os.execv(sys.executable, [sys.executable, *sys.argv])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(HERE.parents[2]))
    ap.add_argument("--port", type=int, default=8766)
    a = ap.parse_args(argv)
    srv = make_server(a.root, a.port)
    threading.Thread(target=restart_on_change, daemon=True).start()
    print(f"http://127.0.0.1:{srv.server_port}/", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
