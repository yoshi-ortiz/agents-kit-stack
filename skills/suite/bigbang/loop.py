"""loop: the runbooks an agent follows, and the session ledger that keeps one CTO and one SWE."""
import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path

from base import STATE, TEMPLATES, Fail, Module, append_jsonl, git, git_out, ignore_action, jsonl, read_rail, runbooks_dir, skill_runbook, \
    template, write_new

LEDGER = f"{STATE}/sessions.jsonl"
ROLES = ("ceo", "cto", "swe")


STAMP = re.compile(r"\n<!-- bigbang template ([0-9a-f]{12}); edit freely, bigbang then leaves it alone -->\n\Z")


def digest(body):
    return hashlib.sha256(body.encode()).hexdigest()[:12]


def stamped(body):
    """A runbook as bigbang writes it: the template plus a stamp of its own hash, so later runs can tell edits."""
    return f"{body}\n<!-- bigbang template {digest(body)}; edit freely, bigbang then leaves it alone -->\n"


def unstamp(text):
    """(body, stamp sha or None)."""
    match = STAMP.search(text)
    return (text[:match.start()], match.group(1)) if match else (text, None)


def now():
    return datetime.now(timezone.utc)


def stamp(moment=None):
    return (moment or now()).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_ts(text):
    try:
        return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def main_checkout(path):
    """The main checkout of path's repository: every worktree shares its ledger, so the graph is one."""
    common = git_out(path, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if common and Path(common).name == ".git":
        return Path(common).parent
    return Path(git_out(path, "rev-parse", "--show-toplevel") or path)


def sessions(root, stale_hours, moment=None):
    """{name: {role, id, last, live, stale}} from the ledger rows, in order."""
    moment = moment or now()
    found = {}
    for row in jsonl(main_checkout(Path(root)) / LEDGER):
        name, op = row.get("name"), row.get("op")
        if not name:
            continue
        if op == "start":
            found[name] = {"role": row.get("role"), "id": row.get("id"), "ticket": row.get("ticket"),
                           "worktree": row.get("worktree"), "branch": row.get("branch"),
                           "last": row.get("ts"), "live": True}
        elif name in found:
            found[name]["last"] = row.get("ts")
            if op in ("end", "park"):
                found[name]["live"] = False
    for entry in found.values():
        last = parse_ts(entry["last"])
        entry["stale"] = entry["live"] and (last is None or (moment - last).total_seconds() > stale_hours * 3600)
    return found


def live(root, stale_hours, moment=None):
    return {n: e for n, e in sessions(root, stale_hours, moment).items() if e["live"] and not e["stale"]}


def stale_hours(rail):
    value = (rail.get("loop") or {}).get("stale_hours", 3) if isinstance(rail.get("loop"), dict) else 3
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0 else 3


def limits(rail):
    """Live sessions allowed per role: one CTO; `[loop] swe` goldfish (default 1), each on its own ticket."""
    loop = rail.get("loop") if isinstance(rail.get("loop"), dict) else {}
    swe = loop.get("swe", 1)
    return {"cto": 1, "swe": swe if isinstance(swe, int) and not isinstance(swe, bool) and swe >= 1 else 1}


def doubles(root, hours, moment=None, rail=None):
    """Roles over their limit, and tickets held by two live sessions (the per-ticket lock, like a per-ref CAS)."""
    cap, by_role, by_ticket = limits(rail or {}), {}, {}
    for name, entry in live(root, hours, moment).items():
        by_role.setdefault(entry["role"], []).append(name)
        if entry.get("ticket"):
            by_ticket.setdefault(entry["ticket"], []).append(name)
    over = {role: names for role, names in by_role.items() if role in cap and len(names) > cap[role]}
    over.update({f"ticket {t}": names for t, names in by_ticket.items() if len(names) > 1})
    return over


class Loop(Module):
    name = "loop"
    runbooks = ("prototype.md", "loop.md", "ship.md")

    def paths(self, ctx):
        """(path relative to the root, template name) for each runbook, under the project's runbook home."""
        home = runbooks_dir(ctx.rail)
        return [(skill_runbook(ctx.root, f"{home}/{r}"), f"runbooks/{r}") for r in self.runbooks]

    def behind(self, ctx):
        """(runbook, template, why) for runbooks bigbang may rewrite: stamped and unedited but behind the template,
        or a plain copy of the template (adopted by hand) that still needs its stamp so later updates reach it."""
        out = []
        for r, t in self.paths(ctx):
            path = ctx.root / r
            if path.is_file():
                body, sha = unstamp(path.read_text())
                if sha == digest(body) and body != template(t):
                    out.append((r, t, "is behind the bigbang template"))
                elif sha is None and body == template(t):
                    out.append((r, t, "has no bigbang stamp"))
        return out

    def probe(self, ctx):
        fails = [Fail(f"{r} missing", "bigbang (writes it from the template)")
                 for r, _ in self.paths(ctx) if not (ctx.root / r).is_file()]
        fails += [Fail(f"{r} {why}", "bigbang (rewrites it; nobody edited it)") for r, _, why in self.behind(ctx)]
        for path, files in unsaved(ctx.root, stale_hours(ctx.rail)):
            fails.append(Fail(f"unsaved work: {path.name} has {files} uncommitted file(s) and no live session",
                              f"the CTO commits it as WIP on its branch (cd {path} && git add -A && git commit -m "
                              "'WIP: …') or hands the worktree to a goldfish; a CEO delegates this, never runs it"))
        notes = (ctx.rail.get("loop") or {}).get("notes")
        if isinstance(notes, str) and not (ctx.root / notes).is_file():
            fails.append(Fail(f"[loop] notes names {notes}, which is missing", "write it, or drop the key"))
        from base import ignore_lines
        if ignore_lines(ctx.root, [LEDGER]):
            fails.append(Fail(f"{LEDGER} is not ignored by git", "bigbang (adds it to .gitignore)"))
        return fails

    def apply(self, ctx):
        actions = [(f"write {r}", lambda r=r, t=t: write_new(ctx.root / r, stamped(template(t))))
                   for r, t in self.paths(ctx) if not (ctx.root / r).is_file()]
        actions += [(f"update {r} to the bigbang template", lambda r=r, t=t: (ctx.root / r).write_text(stamped(template(t))))
                    for r, t, _ in self.behind(ctx)]
        return actions + ignore_action(ctx.root, [LEDGER])

    def report(self, ctx):
        """A runbook that differs from the template without a matching stamp is the owner's: name how to adopt it."""
        lines = []
        for r, t in self.paths(ctx):
            path = ctx.root / r
            if path.is_file() and not r.startswith("skills/"):  # a skill's own runbook is its source, not a template copy
                body, sha = unstamp(path.read_text())
                if sha != digest(body) and body != template(t):
                    lines.append(f"{self.name}: {r} differs from the template (owner-edited or older): "
                                 f"to adopt it, cp {TEMPLATES / t} {r} and run bigbang")
        return lines


class Babysitter(Loop):
    name = "babysitter"
    runbooks = ("babysitter.md", "pits.md")

    def probe(self, ctx):
        fails = super().probe(ctx)
        base, here = ctx.rail.get("base", "dev"), git_out(ctx.root, "branch", "--show-current")
        running = live(ctx.root, stale_hours(ctx.rail))
        if running and here and here != base and not (ctx.root / ".git").is_file():
            fails.append(Fail(f"the shared checkout is on `{here}`, not `{base}`, while {', '.join(running)} run in it",
                              f"git switch {base}; do branch work in its own worktree (git worktree add .worktrees/{here} {here})"))
        for role, names in doubles(ctx.root, stale_hours(ctx.rail), rail=ctx.rail).items():
            fails.append(Fail(f"too many live sessions for {role}: {', '.join(names)}",
                              "bigbang ledger end <name> <sha> (or park <name>) until the count fits"))
        return fails

    def report(self, ctx):
        running = live(ctx.root, stale_hours(ctx.rail))
        return super().report(ctx) + [f"babysitter: live {', '.join(f'{n} ({e['role']})' for n, e in running.items()) or 'none'}"]


def worktrees(root):
    """[(path, branch)] for each linked worktree of root's repository (the main checkout excluded)."""
    found, path, branch = [], None, None
    for line in git_out(root, "worktree", "list", "--porcelain").splitlines() + [""]:
        if line.startswith("worktree "):
            path, branch = Path(line[9:]), None
        elif line.startswith("branch "):
            branch = line[7:].removeprefix("refs/heads/")
        elif not line and path:
            if path.resolve() != Path(root).resolve():
                found.append((path, branch))
            path = None
    return found


def dirty(path):
    """Uncommitted changes in a worktree: its progress exists only on that disk until committed."""
    return [l for l in git_out(path, "status", "--porcelain").splitlines() if l.strip()]


def unsaved(root, hours, moment=None):
    """(path, files) for worktrees holding uncommitted work that no live session owns: progress at risk."""
    owned = {e.get("worktree") for e in live(root, hours, moment).values()}
    return [(p, len(d)) for p, _ in worktrees(root) if str(p) not in owned and (d := dirty(p))]


def graph(root, hours, out, moment=None):
    """`bigbang ledger graph`: each live session, its role, ticket, worktree and branch."""
    running = live(root, hours, moment)
    if not running:
        out("graph: no live sessions")
        return 0
    for role in ROLES:
        for name, e in running.items():
            if e["role"] == role:
                where = Path(e["worktree"]).name if e.get("worktree") else "?"
                out(f"graph: {role} {name}" + (f" [{e['ticket']}]" if e.get("ticket") else "")
                    + f" · {where} ({e.get('branch') or '?'})")
    return 0


def ledger_main(cwd, args, out=print, moment=None):
    """`bigbang ledger start <role> <name> <session-id> [ticket] | end <name> <sha> | park <name>`: the one ledger
    writer. Goldfish run in parallel up to `[loop] swe`, never two on one ticket: contention is per ticket, not
    per checkout (independent branches move in parallel; only the same ref serializes)."""
    here = Path(git_out(cwd, "rev-parse", "--show-toplevel") or cwd)
    root = main_checkout(Path(cwd))
    rail = read_rail(root)
    if args[:1] == ["graph"]:
        return graph(root, stale_hours(rail), out, moment)
    hours, cap = stale_hours(rail), limits(rail)
    usage = "bigbang ledger start <role> <name> <session-id> [ticket] | end <name> <sha> | park <name> | graph"
    op, rest = (args[0], args[1:]) if args else ("", [])
    known = sessions(root, hours, moment)
    if op == "start" and len(rest) in (3, 4):
        role, name, session, ticket = (rest + [None])[:4]
        if role not in ROLES:
            out(f"FAIL: ledger: role {role} · fix: use one of {', '.join(ROLES)}")
            return 1
        if name in known and known[name]["live"] and not known[name]["stale"]:
            out(f"FAIL: ledger: {name} is already live · fix: pick a new name, or end {name}")
            return 1
        running = live(root, hours, moment)
        if role == "swe" and here == root:
            out(f"FAIL: ledger: a goldfish writes in its own worktree, not the main checkout · fix: "
                f"git worktree add .worktrees/<branch> -b <branch> {rail.get('base', 'dev')}, and start it there")
            return 1
        sharer = next((n for n, e in running.items() if e.get("worktree") == str(here) and here != root), None)
        if sharer:
            out(f"FAIL: ledger: {sharer} already writes in {here} · fix: one session per worktree; add another")
            return 1
        holder = next((n for n, e in running.items() if ticket and e.get("ticket") == ticket), None)
        if holder:
            out(f"FAIL: ledger: {holder} holds ticket {ticket} · fix: wait for its report, or end {holder}")
            return 1
        busy = [n for n, e in running.items() if e["role"] == role]
        if role in cap and len(busy) >= cap[role]:
            what = f"the live {role}" if cap[role] == 1 else f"one of {len(busy)} live {role} ([loop] {role} = {cap[role]})"
            out(f"FAIL: ledger: {busy[0]} is {what} · fix: bigbang ledger end {busy[0]} <sha> (or park {busy[0]}) first")
            return 1
        from types import SimpleNamespace
        import burndown

        ctx = SimpleNamespace(root=root, rail=rail)
        if roadmap := burndown.read_roadmap(ctx):
            failures = list(burndown.dispatch_handoffs(root, roadmap, ticket))
            if rail.get("budget"):
                failures += burndown.budget(root, rail, roadmap, burndown.rows(ctx))
            if failures:
                for failure in failures:
                    out(failure.line("ledger"))
                return 1
        row = {"ts": stamp(moment), "op": "start", "role": role, "name": name, "id": session}
        if ticket:
            row["ticket"] = ticket
        row["worktree"], row["branch"] = str(here), git_out(here, "branch", "--show-current")
    elif op == "end" and len(rest) == 2:
        name, sha = rest
        if name not in known:
            out(f"FAIL: ledger: no session {name} · fix: name a started session")
            return 1
        if git(root, "cat-file", "-e", f"{sha}^{{commit}}").returncode:
            out(f"FAIL: ledger: {sha} is not a commit here · fix: end {name} with the sha it delivered")
            return 1
        held = known[name].get("worktree")
        if held and Path(held).is_dir() and dirty(Path(held)):
            out(f"FAIL: ledger: {name} leaves uncommitted work in {held} · fix: commit it on the ticket branch first")
            return 1
        row = {"ts": stamp(moment), "op": "end", "name": name, "sha": sha}
    elif op == "park" and len(rest) == 1:
        if rest[0] not in known:
            out(f"FAIL: ledger: no session {rest[0]} · fix: name a started session")
            return 1
        held = known[rest[0]].get("worktree")
        if held and Path(held).is_dir() and dirty(Path(held)):
            out(f"FAIL: ledger: {rest[0]} leaves uncommitted work in {held} · fix: commit it as WIP on the "
                "ticket branch, then park")
            return 1
        row = {"ts": stamp(moment), "op": "park", "name": rest[0]}
    else:
        out(f"FAIL: ledger: bad arguments · fix: {usage}")
        return 1
    append_jsonl(root / LEDGER, row)
    out(f"ok: ledger: {op} {row['name']}")
    return 0
