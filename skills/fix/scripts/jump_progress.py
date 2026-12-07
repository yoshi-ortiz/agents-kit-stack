"""Busy-chain quantum jump decisions. The host executes the returned action."""

import json
import sys
import tomllib
from pathlib import Path
from types import SimpleNamespace

import jump
import spend


def campus(cwd):
    bigbang = str(Path(__file__).resolve().parents[2] / "kit/bigbang")
    if bigbang not in sys.path:
        sys.path.insert(0, bigbang)
    import burndown

    root = Path(cwd).resolve()
    rail = tomllib.loads((root / "guardrail.toml").read_text())
    ctx = SimpleNamespace(root=root, rail=rail)
    roadmap = burndown.read_roadmap(ctx)
    if not rail.get("base") or not roadmap or not roadmap.order or roadmap.fails(rail):
        raise ValueError("campus needs a configured base and a valid roadmap")
    if not burndown.receipts_conf(rail)[1] or not (rail.get("burndown") or {}).get("select"):
        raise ValueError("campus needs a tagged test command and required receipts")
    sha = burndown.base_sha(ctx)
    history = burndown.rows(ctx)
    digest = burndown.roadmap_hash(ctx)
    name = burndown.roadmap_file(rail)
    committed = burndown.git(ctx.root, "rev-parse", "--verify", f"{sha}:{name}") if sha else None
    working = burndown.git(ctx.root, "hash-object", "--", name)
    if not committed or committed.returncode or working.returncode or committed.stdout.strip() != working.stdout.strip():
        raise ValueError("commit the campus roadmap on its configured base before arming recovery")
    if not history or history[-1].get("sha") != sha or history[-1].get("roadmap") != digest:
        raise ValueError("refresh the burndown for the current base and roadmap")
    return burndown, ctx, roadmap, sha, history, digest


def progress(cwd, ticket, now):
    _, ctx, roadmap, sha, history, digest = campus(cwd)
    states = history[-1].get("states", {})
    ticket = ticket or next((item for item in roadmap.order if states.get(item) in ("open", "red", "green")), None)
    state = states.get(ticket)
    if ticket is not None and (ticket not in roadmap.order or not state):
        raise ValueError("ticket is absent from the current burndown")
    budget = (ctx.rail.get("budget") or {}).get("flat_stop")
    since = jump.when(spend.last_new_live(history, roadmap.order) or history[0]["ts"])
    if type(budget) is not int or budget <= 0 or since.tzinfo is None or since > now:
        raise ValueError("flat budget or its baseline is unavailable")
    used = spend.transcript_input(ctx.root, since) + spend.codex_input(ctx.root, since)
    return ticket, state, used, budget, ctx.rail["base"], sha, digest, jump.shot_prompt(ctx.rail)


def event(cwd, ticket, caller, sessions, tank, now, log, record, confirmation=None, delivery=False):
    cwd = str(Path(cwd).resolve())
    present = {s["sessionId"]: s for s in sessions if s.get("sessionId")}
    cto = present.get(caller, {})
    ceo_id = cto.get("nestedUnder")
    ceo = present.get(ceo_id, {})
    if not all(s.get("cwd") == cwd and s.get("live", True) and not s.get("isArchived")
               for s in (cto, ceo)) or (jump.role(cto), jump.role(ceo)) != ("cto", "ceo"):
        return "unproven", "host must show the campus CTO nested under its CEO"

    def append(row, phase, **fields):
        data = {**row, **fields, "phase": phase}
        jump.tankgate.atomic_append(log, json.dumps(data) + "\n")

    with jump.campus_lock(cwd), jump.locked_log(log) as log:
        rows = jump.read_jsonl(log, strict=True)
        pending = jump.pending_jump(rows, cwd)
        if pending and ((pending["old_ceo"], pending["ticket"]) != (ceo_id, ticket)
                        or pending.get("caller", caller) != caller):
            return "wait", "another recovery owns this campus"
        if confirmation:
            child = present.get(confirmation, {})
            if (not pending or pending["phase"] != "reserved" or confirmation in pending["previous_sessions"]
                    or child.get("nestedUnder") != caller or child.get("cwd") != cwd or not child.get("live", True)
                    or child.get("isArchived") or jump.role(child) != "ceo"):
                return "unproven", "replacement is not a new nested campus CEO in the host listing"
            append(pending, "started", new_ceo=confirmation, started=now.timestamp())
            return "started", f"{confirmation}; route stranded reports using --handoff {confirmation}"
        if pending and pending["phase"] == "reserved":
            return "wait", "start already reserved; reconcile the host listing before retrying"

        _, state, used, budget, base, sha, digest, prompt = progress(cwd, ticket, now)
        if state not in ("open", "red", "green") or used <= budget:
            if pending and record:
                append(pending, "cancelled")
            return "none", f"{ticket} is {state}; {used:,} of {budget:,} flat input spent"
        if pending and (pending["base"], pending["roadmap"]) != (base, digest):
            return "wait", "campus goal or base changed during quiescence"

        # Include worktrees and nested descendants, even when their working directory is elsewhere.
        scope = {sid for sid, s in present.items()
                 if s.get("cwd") and Path(s["cwd"]).resolve().is_relative_to(Path(cwd))}
        while True:
            expanded = scope | {sid for sid, s in present.items() if s.get("nestedUnder") in scope}
            if expanded == scope:
                break
            scope = expanded
        chain = [present[sid] for sid in scope - {caller}
                 if present[sid].get("live", True) and not present[sid].get("isArchived")]
        if delivery or any(s.get("state") in ("needs_input", "paused", "interrupted", "stopped") for s in chain):
            return "wait", "resolve the pending delivery or owner decision first"
        age = now.timestamp() - (tank or {}).get("ts", 0)
        if not 0 <= age <= jump.FRESH:
            return "wait", "no fresh plan reading"
        if any(r.get("cwd") == cwd and r.get("phase") not in ("observed", "quiesce", "cancelled")
               and now.timestamp() - r["ts"] < jump.HOUR for r in rows):
            return "wait", "campus jumped within the hour"
        if not record:
            return "quiesce", "use --record to hold new dispatch and park the old writers"
        if not pending or pending["phase"] == "observed":
            append(dict(cwd=cwd, caller=caller, old_ceo=ceo_id, ticket=ticket, base=base, sha=sha,
                        roadmap=digest, ts=now.timestamp(), prompt=prompt,
                        writers=sorted(s["sessionId"] for s in chain)), "quiesce")
            return "quiesce", f"{ticket} spent {used:,} input above {budget:,}; park old writers"
        if any(jump.working(s) or s.get("state") not in ("idle", "completed", "finished") for s in chain):
            return "quiesce", "waiting for the old writers to become idle"
        if any(sid not in present for sid in pending.get("writers", ())):
            return "quiesce", "waiting for a complete host listing of the old writers"
        import loop
        holders = loop.sessions(Path(cwd), stale_hours=0, moment=now)
        outstanding = sorted(name for name, entry in holders.items()
                             if entry["live"] and entry["role"] in ("cto", "swe") and entry["id"] != caller)
        if outstanding:
            return "quiesce", "end or park ledger writers: " + ", ".join(outstanding)
        append(pending, "reserved", ts=now.timestamp(), sha=sha, previous_sessions=sorted(present))
        return "jump", f"{caller} starts one nested CEO in {cwd} with `{prompt}`; confirm the child ID"


def verify(attempt, now):
    if attempt["phase"] != "started":
        return "waiting", "replacement start has not been confirmed"
    bd, ctx, _, current, history, digest = campus(attempt["cwd"])
    if (digest, ctx.rail["base"]) != (attempt["roadmap"], attempt["base"]):
        return "unproven", "campus roadmap or base changed since the attempt"
    ancestor = lambda a, b: bd.git(ctx.root, "merge-base", "--is-ancestor", a, b).returncode == 0
    ticket, began = attempt["ticket"], attempt["started"]
    for row in history:
        sha = row["sha"]
        if (row.get("roadmap") == digest and row.get("states", {}).get(ticket) == "live"
                and began <= jump.when(row["ts"]).timestamp() <= min(now.timestamp(), began + jump.WINDOW)
                and sha != attempt["sha"] and ancestor(attempt["sha"], sha) and ancestor(sha, current)):
            files = bd.receipt_files(ctx, sha, ticket)
            if files and bd.serves(ctx, sha, files):
                return "kept", f"{ticket} is newly live at {sha[:12]} with a committed receipt"
    if now.timestamp() < began + jump.WINDOW:
        return "waiting", f"{ticket} has no verified live gain yet"
    return "reverted", f"{ticket} did not become live within the hour"
