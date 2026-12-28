"""grades: he scores what was delivered on a page of this machine, and each touch is one row of a CSV that both directors read.

  python3 adk/grades.py serve [PORT]      the page, at http://localhost:8932
  python3 adk/grades.py read [lab|adk]    what his last word on each deliverable orders, first things first, with its score and its cost

In ~/.claude/adk/grades: `items.json`, what he can score, with its pictures in `img/`, `work`, the names of the helpers that made it, and `since`, the UTC day they began; `grades.csv`, only added to, one row a touch. "FOCUS ON SAVING THE UI
INTERACTIONS ON A CSV FROM A LIGHT ORM" (404070eb, 2026-12-28). It is his private word, so it is not in the repo."""
import csv
import fcntl
import json
import re
import sys
import time
from dataclasses import asdict, dataclass, fields
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOME = Path.home() / ".claude/adk/grades"
PAGE = Path(__file__).with_name("grades.html")
LONGEST = 4000  # characters of one comment


@dataclass
class Grade:
    at: str
    item: str
    director: str
    title: str
    vote: str = ""  # like, dislike or none
    stars: str = ""  # 0 to 5; empty is no score, and 0 is one
    vetoed: str = ""  # yes or empty
    comment: str = ""


class Table:
    """One dataclass kept as the rows of one CSV. Rows are added and never changed; the last one of a key is what holds."""
    def __init__(self, path, model):
        self.path, self.model, self.names = Path(path), model, [f.name for f in fields(model)]

    def add(self, row):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", newline="", encoding="utf-8") as out:
            fcntl.flock(out, fcntl.LOCK_EX)
            table = csv.DictWriter(out, self.names)
            if not self.path.stat().st_size:
                table.writeheader()
            table.writerow(asdict(row))
        return row

    def all(self):
        if not self.path.is_file():
            return []
        with self.path.open(newline="", encoding="utf-8") as rows:
            return [self.model(**{n: r.get(n) or "" for n in self.names}) for r in csv.DictReader(rows)]

    def last(self, key):
        return {getattr(r, key): r for r in self.all()}


def items(home=HOME):
    return json.loads((home / "items.json").read_text(encoding="utf-8"))


def graded(said, known):
    """A Grade from what the page sent, or ValueError: nothing else gets into the file."""
    item = next((i for i in known if i["id"] == said.get("item")), None)
    vote, stars, vetoed, comment = (said.get(k) for k in ("vote", "stars", "vetoed", "comment"))
    if not item or vote not in ("", "like", "dislike") or stars not in ("", *"012345") or vetoed not in ("", "yes") or not isinstance(comment, str) or len(comment) > LONGEST:
        raise ValueError("not a grade")
    return Grade(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), item["id"], item["director"], item["title"], vote, stars, vetoed, comment)


def means(g):
    """(rank, order): what he said each mark means (404070eb, 2026-12-28). The vote judges the idea and the stars the execution, so no average mixes them."""
    stars = int(g.stars) if g.stars else None
    if g.vetoed:
        return 0, "STOP: vetoed, the tokens were drained. Report what it cost"
    if stars == 0:
        return 1, "REDO: horrible execution" + ("; the idea is right" if g.vote == "like" else "")
    if g.vote == "dislike":
        return (6, "STOP: beautiful, and never required") if stars and stars >= 4 else (2, "REFRAME the proposal")
    if stars is None:
        return (3, "SHOW how it works: right idea, unclear implementation") if g.vote else (4, "READ his comment: no mark yet")
    if stars >= 4:
        return 7, "KEEP it" + ("" if g.vote else "; he has not judged the idea")
    return 5, "IMPROVE the execution" + ("; the idea is right" if g.vote else "; he has not judged the idea")


def score(g):
    """0 to 100: the idea gives 50, or 25 while he has not judged it; each star gives 10; a veto leaves 0."""
    return 0 if g.vetoed else {"like": 50, "": 25, "dislike": 0}[g.vote] + 10 * int(g.stars or 0)


def ranked(rows, cost):
    """What stops or is redone first, then what he took the time to write about, then by order, score and cost."""
    return sorted((g for g in rows if g.vote or g.stars or g.vetoed or g.comment),
                  key=lambda g: (min(means(g)[0], 2), not g.comment, means(g)[0], score(g), -(cost.get(g.item) or 0)))


def costs(known, shift):
    """{item: usd} at API prices, for each one whose helpers are named; the rest is not known, never 0."""
    since = min((i["since"] for i in known if i.get("work")), default="")
    made = shift(since + "T00:00:00") if since else []
    return {i["id"]: sum(row[0] or 0 for row in found) for i in known if (found := [row for row in made if row[-1] in i.get("work", ())])}


SHOWN = r"\b(?:sketch|blueprint|wireframe|mock-?up|infogra\w+|projection|proyecci[oó]n|maqueta|project brief|aesthetics?|legib\w+|unlegible)\b"


def marks(home=HOME, most=8):
    """What he already said of the pages he was shown, newest first: his comments on the grading page, his answers about one, and his corrections. The one who draws and the one who judges read the same list,
    so he says a thing once: "keep orchestrating upstream quality" (d5282935, 2026-12-24), and five pages then came to him at two stars with the same fault."""
    import facepalm
    import pool
    said = [(g.at, f"{g.title}{f', {g.stars}/5' if g.stars else ''}", g.comment) for g in Table(home / "grades.csv", Grade).last("item").values() if g.director == "lab" and g.comment]
    said += [(at, ask, his) for at, ask, his in pool.answered() if re.search(SHOWN, f"{ask} {his}", re.I)]
    said += [(r["sent"], "his correction", " ".join(r["his"].split())) for r in facepalm.book()[0].values() if r.get("his") and re.search(SHOWN, r["his"], re.I)]
    return [f'{what}: "{words}"' for _, what, words in sorted(said, reverse=True) if len(words) <= 200][:most]


class Page(SimpleHTTPRequestHandler):
    home = HOME

    def __init__(self, *args, **kw):
        super().__init__(*args, directory=str(self.home / "img"), **kw)

    def log_message(self, *_):
        pass

    def mine(self):
        """Only this machine's own page: another site open in his browser can neither read nor write here."""
        port = self.server.server_address[1]
        hosts = {f"localhost:{port}", f"127.0.0.1:{port}"}
        return self.headers.get("Host") in hosts and self.headers.get("Origin", "http://" + self.headers["Host"]).removeprefix("http://") in hosts

    def answer(self, code, body, kind="application/json"):
        body = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        for name, value in (("Content-Type", kind + "; charset=utf-8"), ("Content-Length", str(len(body))), ("Cache-Control", "no-store")):
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.mine():
            return self.answer(403, {})
        if self.path == "/":
            return self.answer(200, PAGE.read_bytes(), "text/html")
        if self.path == "/grades":
            return self.answer(200, {"items": items(self.home), "grades": {k: asdict(g) for k, g in Table(self.home / "grades.csv", Grade).last("item").items()}})
        if self.path.startswith("/img/"):
            self.path = self.path[4:]
            return super().do_GET()
        self.answer(404, {})

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        if not self.mine() or self.path != "/grades" or self.headers.get("Content-Type") != "application/json" or size > LONGEST * 8:
            return self.answer(403, {})
        try:
            row = graded(json.loads(self.rfile.read(size)), items(self.home))
        except (ValueError, AttributeError, TypeError):
            return self.answer(400, {})
        self.answer(200, asdict(Table(self.home / "grades.csv", Grade).add(row)))


def main(what="", more=""):
    if what == "serve":
        ThreadingHTTPServer(("127.0.0.1", int(more or 8932)), Page).serve_forever()
    elif what == "read":
        from score import shift
        cost = costs(items(), shift)
        for n, g in enumerate(ranked([g for g in Table(HOME / "grades.csv", Grade).last("item").values() if more in ("", g.director)], cost), 1):
            marks = ", ".join(filter(None, (g.vote or "no vote", f"{g.stars}/5" if g.stars else "no stars", g.vetoed and "VETOED")))
            print(f"{n}. {g.director} {g.item}: {means(g)[1]}. {score(g)}/100 ({marks}), {f'{cost[g.item]:.2f} usd' if g.item in cost else 'cost not known'}" + (f"\n   he wrote: {json.dumps(g.comment, ensure_ascii=False)}" if g.comment else ""))
    else:
        print(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:3])
