"""tanks: token spend per agent on the full case suite, graded on end state, kept or reverted by a computed verdict.

Ported from homelab-infra cpu/platform/eval/agent-shot (run.py, grade.py, fixture.py). Paid tanks run only with
--paid; every other run costs $0 (the oracle).
"""
import hashlib
import json
import math
import os
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

from base import Fail, Module, git, git_out, ignore_action, read_rail, sh, tail

CASES = "tanks/cases.json"
CARD = "tanks/card.json"


def tanks_dir(root):
    """The project's tank suite home: `[tanks] dir` in guardrail.toml, else tanks/."""
    t = read_rail(root).get("tanks")
    return t["dir"].strip("/") if isinstance(t, dict) and isinstance(t.get("dir"), str) and t["dir"].strip("/") else "tanks"


def cases_file(root):
    return f"{tanks_dir(root)}/cases.json"


def card_file(root):
    return f"{tanks_dir(root)}/card.json"
LEDGER = "TANKS.md"
ARTIFACTS = ".bigbang/tanks"
HERE = Path(__file__).absolute()
FIXTURES = HERE.parent / "fixtures"
CASE_KEYS = ("id", "fixture", "prompt", "grade", "oracle")
QUOTA = re.compile(r"(hit your (weekly|session|5-hour|usage) limit|usage limit|rate limit|out of extra usage|"
                   r"limit · resets|quota reached)", re.I)
KEEP_ENV = ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR", "USER", "SHELL", "TERM")
LEDGER_HEADER = ("| Date | Change | Tank | Pass before → after | Tokens/pass before → after (± spread) | Verdict |\n"
                 "| --- | --- | --- | --- | --- | --- |\n")
RUN_TIMEOUT = 900


# Adapters ----------------------------------------------------------------------
# Each turns one headless run into the adapter contract:
# {case, rep, tank, pass, input, output, cache_read, cache_write, cost_usd, latency_ms, turns, model}

def claude_command(prompt):
    return ["claude", "-p", prompt, "--output-format", "json", "--permission-mode", "acceptEdits"]


def claude_usage(stdout):
    """`claude -p --output-format json`: one result object (homelab run.py:329 reads the same keys)."""
    data = json.loads(stdout.strip().splitlines()[-1]) if stdout.strip() else {}
    usage = data.get("usage") or {}
    models = sorted((data.get("modelUsage") or {}).keys())
    return {"input": usage.get("input_tokens", 0), "output": usage.get("output_tokens", 0),
            "cache_read": usage.get("cache_read_input_tokens", 0),
            "cache_write": usage.get("cache_creation_input_tokens", 0),
            "cost_usd": data.get("total_cost_usd"), "turns": data.get("num_turns", 0),
            "model": ",".join(models), "error": bool(data.get("is_error"))}


def codex_command(prompt, model=None, effort=None):
    """Fresh CLI session with explicit, reviewable model routing; never resume old usage."""
    if not isinstance(model, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/-]*", model) or effort not in {
            "none", "minimal", "low", "medium", "high", "xhigh", "max", "ultra"}:
        raise ValueError("Codex tank requires explicit model and effort in [tanks.codex]")
    return ["codex", "exec", "--json", "--skip-git-repo-check", "--sandbox", "workspace-write",
            "--model", model, "-c", f"model_reasoning_effort={effort}", prompt]


def codex_usage(stdout):
    """Read a fresh exec stream's final cumulative total, not a sum of thread totals.

    Cached/cache-write input and reasoning output are subsets of their totals.
    Optional counters default to zero for older CLI versions. Failed streams
    retain any valid measured usage but cannot turn into a passing task.
    """
    row = dict(input=0, output=0, cache_read=0, cache_write=0, reasoning_output=0,
               cost_usd=None, turns=0, model="", error=False)
    try:
        events = [json.loads(line) for line in stdout.splitlines() if line.strip()]
        if not events or any(not isinstance(e, dict) for e in events):
            raise ValueError("Codex output needs JSONL event objects")
        starts = [e for e in events if e.get("type") == "thread.started"]
        if len(starts) != 1 or not isinstance(starts[0].get("thread_id"), str) or not starts[0]["thread_id"]:
            raise ValueError("Codex usage needs one fresh thread; resumed/mixed streams are unsupported")
        previous = None
        keys = ("input_tokens", "cached_input_tokens", "cache_write_input_tokens",
                "output_tokens", "reasoning_output_tokens")
        for event in events:
            if event.get("type") != "turn.completed":
                continue
            usage = event.get("usage")
            if not isinstance(usage, dict) or not {"input_tokens", "cached_input_tokens", "output_tokens"} <= usage.keys():
                raise ValueError("Codex usage is missing required counters")
            values = {k: usage.get(k, 0) for k in keys}
            if any(type(v) is not int or v < 0 for v in values.values()):
                raise ValueError("Codex token counters must be nonnegative integers")
            if values["cached_input_tokens"] + values["cache_write_input_tokens"] > values["input_tokens"]:
                raise ValueError("Codex cached input exceeds total input")
            if values["reasoning_output_tokens"] > values["output_tokens"]:
                raise ValueError("Codex reasoning output exceeds total output")
            if previous and any(values[k] < previous[k] for k in keys):
                raise ValueError("Codex cumulative usage decreased")
            previous = values
            row.update(input=values["input_tokens"] - values["cached_input_tokens"] - values["cache_write_input_tokens"],
                       cache_read=values["cached_input_tokens"], cache_write=values["cache_write_input_tokens"],
                       output=values["output_tokens"], reasoning_output=values["reasoning_output_tokens"],
                       turns=row["turns"] + 1)
        if not row["turns"]:
            raise ValueError("Codex emitted no completed usage")
        if any(e.get("type") in ("error", "turn.failed") for e in events):
            raise ValueError("Codex emitted a failed/error event")
    except (ValueError, TypeError) as error:
        row.update(error=True, detail=str(error))
    return row


def agy_command(prompt):
    return ["agy", "-p", prompt, "--output-format", "json", "--mode", "accept-edits",
            "--model", os.environ.get("AGY_TANK_MODEL", "gemini-4-neon-medium")]


def agy_usage(stdout):
    """`agy -p --output-format json`: one result object on the last line (shape seen 2026-11-30, a quota error run)."""
    lines = [line for line in stdout.splitlines() if line.strip().startswith("{")]
    data = json.loads(lines[-1]) if lines else {}
    usage = data.get("usage") or {}
    # input_tokens is assumed to exclude cache reads, as claude reports; unverified until a passing run is saved
    return {"input": usage.get("input_tokens", 0), "output": usage.get("output_tokens", 0) + usage.get("thinking_tokens", 0),
            "cache_read": usage.get("cache_read_tokens", 0), "cache_write": 0, "cost_usd": None,
            "turns": data.get("num_turns", 0), "model": "",
            "error": not data or data.get("status") == "ERROR" or data.get("finished_reason") == "error"}


# tank -> (binary, command builder, usage parser) or the reason it is unmeasured
ADAPTERS = {
    "claude-code": ("claude", claude_command, claude_usage),
    "codex": ("codex", codex_command, codex_usage),
}
UNVERIFIED = {  # flags checked 2026-11-27; the usage fields need one saved real run (spec build step 8)
    "cursor": "cursor-agent -p --output-format json: usage fields unverified",
    "pi": "pi -p --mode json: usage fields unverified",
    "antigravity": "agy -p --output-format json: agy_usage reads usage per a quota-error run; no passing run saved "
                   "yet (2026-11-30 capture hit the individual quota)",
}
HEADLESS_NONE = {"zed": "no headless agent CLI"}


def unmeasured(agents, measured=()):
    """{tank: reason} for configured agents that cannot produce a measured run yet."""
    reasons = {}
    for agent in agents:
        if agent == "codex" and agent not in measured:
            reasons[agent] = "CLI runner integrated; no validated Codex usage in this card (not desktop/cold certification)"
            continue
        if agent in ADAPTERS:
            continue
        if agent in UNVERIFIED:
            saved = FIXTURES / f"{agent}.jsonl"
            reasons[agent] = UNVERIFIED[agent] + ("" if saved.is_file() else f"; save one run as {saved.name}")
        else:
            reasons[agent] = HEADLESS_NONE.get(agent, "no adapter")
    return reasons


def tokens(row):
    """Every token the run processed: the context shot comes back as cache reads on each turn, so it counts."""
    return row["input"] + row["cache_write"] + row["cache_read"] + row["output"]


# Hashes and cases --------------------------------------------------------------

def tree_hash(root, paths, skip=()):
    """sha256 over the path and bytes of every tracked or unignored file under paths, as the working tree holds them."""
    digest = hashlib.sha256()
    listing = git_out(root, "ls-files", "-co", "--exclude-standard", "--", *paths) if paths else ""
    for name in sorted(set(listing.splitlines()) - set(skip)):
        path = Path(root) / name
        if path.is_file():
            digest.update(name.encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def covers(ctx):
    value = (ctx.rail.get("tanks") or {}).get("covers", ["AGENTS.md"])
    return value if isinstance(value, list) else []


def covers_hash(ctx):
    return tree_hash(ctx.root, covers(ctx), skip=(card_file(ctx.root), LEDGER))


def harness(ctx):
    return hashlib.sha256((tree_hash(ctx.root, [tanks_dir(ctx.root) + "/"], skip=(card_file(ctx.root),)) + hashlib.sha256(HERE.read_bytes()).hexdigest())
                          .encode()).hexdigest()


def settings(ctx):
    t = ctx.rail.get("tanks") if isinstance(ctx.rail.get("tanks"), dict) else {}
    return {"agents": t.get("agents", ["claude-code", "codex"]), "reps": t.get("reps", 3),
            "max_cost_usd": t.get("max_cost_usd", 5.0), "price": t.get("price", {}),
            "codex": t.get("codex", {})}


def load_cases(root):
    cf = cases_file(root)
    path = Path(root) / cf
    if not path.is_file():
        return None, [Fail(f"{cf} missing", "bigbang (writes a sample case)")]
    try:
        cases = json.loads(path.read_text())
    except json.JSONDecodeError as error:
        return None, [Fail(f"{cf} is not JSON: {error}", f"fix {cf}")]
    if not isinstance(cases, list) or not cases:
        return None, [Fail(f"{cf} holds no cases", f"add cases to {cf}")]
    fails, seen = [], set()
    for n, case in enumerate(cases):
        missing = [k for k in CASE_KEYS if not isinstance(case, dict) or not case.get(k)]
        if missing:
            fails.append(Fail(f"{cf}[{n}] lacks {', '.join(missing)}", f"give every case {', '.join(CASE_KEYS)}"))
            continue
        if case["id"] in seen:
            fails.append(Fail(f"{cf}: id {case['id']} repeats", "give each case its own id"))
        seen.add(case["id"])
        for key in ("fixture", "prompt", "oracle"):
            if not (Path(root) / case[key]).is_file():
                fails.append(Fail(f"{cf}: {case['id']} {key} {case[key]} missing", f"write {case[key]}"))
    return cases, fails


# Card --------------------------------------------------------------------------

def read_card(root):
    path = Path(root) / card_file(root)
    try:
        data = json.loads(path.read_text()) if path.is_file() else None
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        return None


def codex_evidence(root):
    """Read-only admission for a real current CLI result; unit/oracle rows are not certification."""
    root = Path(root).resolve()
    ctx = SimpleNamespace(root=root, rail=read_rail(root))
    card = read_card(root)
    if not card or card.get("execution_mode") != "live-cli":
        return ["no real Codex CLI card; oracle and injected runners do not certify it"]
    if card.get("covers") != covers_hash(ctx) or card.get("harness") != harness(ctx):
        return ["Codex CLI card is stale for the current code/cases"]
    cases, fails = load_cases(root)
    if fails:
        return ["Codex case definitions are invalid"]
    reps = settings(ctx)["reps"]
    if type(reps) is not int or reps < 1 or not isinstance(card.get("runs"), list):
        return ["Codex repetition count or retained runs are invalid"]
    rows = [r for r in card["runs"] if isinstance(r, dict) and r.get("tank") == "codex"]
    if any(not isinstance(r.get("case"), str) or type(r.get("rep")) is not int for r in rows):
        return ["Codex run identity is invalid"]
    expected = {(c["id"], rep) for c in cases for rep in range(reps)}
    if len(rows) != len(expected) or {(r.get("case"), r.get("rep")) for r in rows} != expected:
        return ["Codex needs one real run for every configured case and repetition"]
    for row in rows:
        if row.get("pass") is not True or row.get("usage_valid") is not True or \
                row.get("exit_code") != 0 or row.get("grade_exit_code") != 0 or row.get("quota"):
            return ["Codex has an incomplete, failed or unmeasured run"]
        try:
            evidence = (root / row["evidence"]).resolve()
            if not evidence.is_relative_to((root / ARTIFACTS).resolve()):
                raise ValueError("evidence is outside the retained run directory")
            meta = json.loads((evidence / "run.json").read_text())
            if meta.get("injected_runner") is not False or meta.get("exit_code") != 0 or meta.get("grade_exit_code") != 0:
                raise ValueError("injected/failed runner provenance")
            command = meta["command"]
            if not isinstance(command, list) or command[:2] != ["codex", "exec"]:
                raise ValueError("not a fresh Codex exec command")
            if command[command.index("--model") + 1] != row["model"] or \
                    f"model_reasoning_effort={row['effort']}" not in command:
                raise ValueError("model/effort provenance mismatch")
            usage = codex_usage((evidence / "stdout.txt").read_text())
            if usage["error"] or any(usage[k] != row[k] for k in ("input", "output", "cache_read", "cache_write")):
                raise ValueError("raw Codex usage does not match the card")
        except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError) as error:
            return [f"invalid retained Codex evidence: {error}"]
    return []


def card_fails(ctx, card):
    if card is None:
        return [Fail(f"{card_file(ctx.root)} missing or unreadable", "bigbang")]
    fails = []
    if card.get("partial"):
        fails.append(Fail(f"{card_file(ctx.root)} is partial ({card.get('stopped') or 'a subset ran'})", "bigbang --paid"))
    if card.get("covers") != covers_hash(ctx):
        fails.append(Fail(f"{card_file(ctx.root)} is stale: covered files changed", "bigbang (and --paid for paid tanks)"))
    if card.get("harness") != harness(ctx):
        fails.append(Fail(f"{card_file(ctx.root)} is stale: cases or runner changed", "bigbang (and --paid)"))
    agents = settings(ctx)["agents"]
    missing = [a for a in agents if a not in card.get("tanks", {}) and a not in card.get("unmeasured", {})]
    if missing:
        fails.append(Fail(f"{card_file(ctx.root)} has no run for {', '.join(missing)}", "bigbang --paid"))
    return fails


def card_stale(ctx):
    """Gate rule 5: one Fail when the card does not hold for the current covered files, else None."""
    card = read_card(ctx.root)
    if card is None or card.get("covers") != covers_hash(ctx):
        return Fail(f"{card_file(ctx.root)} is stale for the covered files", "bigbang --paid")
    return None


def summarize(rows, reps):
    by_case, per_rep = {}, {}
    for r in rows:
        c = by_case.setdefault(r["case"], {"pass": 0, "runs": 0, "input": 0, "output": 0, "cache_read": 0,
                                           "cache_write": 0})
        c["runs"] += 1
        c["pass"] += int(r["pass"])
        for k in ("input", "output", "cache_read", "cache_write"):
            c[k] += r[k]
        rep = per_rep.setdefault(r["rep"], {"tokens": 0, "passes": 0})
        rep["tokens"] += tokens(r)
        rep["passes"] += int(r["pass"])
    passes = sum(int(r["pass"]) for r in rows)
    total = sum(tokens(r) for r in rows)
    per_pass = [v["tokens"] / v["passes"] for v in per_rep.values() if v["passes"]]
    costs = [r["cost_usd"] for r in rows if r["cost_usd"] is not None]
    return {"runs": len(rows), "reps": reps, "pass_rate": round(passes / len(rows), 4) if rows else 0.0,
            **{k: sum(r.get(k, 0) for r in rows) for k in
               ("input", "output", "cache_read", "cache_write", "reasoning_output")},
            "models": sorted({r["model"] for r in rows if r.get("model")}),
            "efforts": sorted({r["effort"] for r in rows if r.get("effort")}),
            "tokens_per_pass": round(total / passes) if passes else None,
            "tokens_per_pass_spread": round(max(per_pass) - min(per_pass)) if len(per_pass) > 1 else 0,
            "cache_read_per_pass": round(sum(r["cache_read"] for r in rows) / passes) if passes else None,
            "cost_usd": round(sum(costs), 6) if rows and len(costs) == len(rows) else None,
            "by_case": by_case}


# Runs --------------------------------------------------------------------------

def tank_env(tank):
    env = {k: v for k, v in os.environ.items() if k in KEEP_ENV}
    if tank == "claude-code":
        env.update({k: v for k, v in os.environ.items() if k.startswith(("ANTHROPIC_", "CLAUDE_CODE_"))})
    elif tank == "codex":
        env.update({k: v for k, v in os.environ.items() if k in
                    ("CODEX_HOME", "OPENAI_API_KEY", "OPENAI_BASE_URL")})
    env.update(GIT_TERMINAL_PROMPT="0", GIT_AUTHOR_NAME="tank", GIT_AUTHOR_EMAIL="tank@example.invalid",
               GIT_COMMITTER_NAME="tank", GIT_COMMITTER_EMAIL="tank@example.invalid")
    return env


def run_one(root, case, tank, rep, runner=None, options=None):
    """One case × rep × tank in a throwaway repo; graded on what the repo holds afterwards."""
    root = Path(root)
    work = Path(tempfile.mkdtemp(prefix=f"tank-{case['id']}-"))
    row = {"case": case["id"], "rep": rep, "tank": tank, "pass": False, "input": 0, "output": 0, "cache_read": 0,
           "cache_write": 0, "cost_usd": 0.0 if tank == "oracle" else None, "latency_ms": 0, "turns": 0,
           "model": "oracle" if tank == "oracle" else "", "quota": False, "detail": ""}
    try:
        successful = False
        evidence = None
        env = tank_env(tank)
        built = sh(["sh", str(root / case["fixture"])], work, env=env)
        if built.returncode:
            row["detail"] = f"fixture exited {built.returncode}: {tail(built.stderr, 3)}"
            return row
        started = time.time()
        if tank == "oracle":
            done = sh(["sh", str(root / case["oracle"])], work, env=env)
            successful = done.returncode == 0
            if done.returncode:
                row["detail"] = f"oracle exited {done.returncode}: {tail(done.stderr, 3)}"
        else:
            binary, command, usage = ADAPTERS[tank]
            prompt = (root / case["prompt"]).read_text()
            selected = command(prompt, **(options or {})) if tank == "codex" else command(prompt)
            evidence_root = root / ARTIFACTS
            evidence_root.mkdir(parents=True, exist_ok=True)
            evidence = Path(tempfile.mkdtemp(prefix=f"{tank}-", dir=evidence_root))
            done = (runner or sh)(selected, work, env=env, timeout=RUN_TIMEOUT)
            (evidence / "stdout.txt").write_text(done.stdout or "")
            (evidence / "stderr.txt").write_text(done.stderr or "")
            (evidence / "run.json").write_text(json.dumps({"command": selected, "exit_code": done.returncode,
                "case": case["id"], "rep": rep, "tank": tank, "injected_runner": runner is not None}, indent=2) + "\n")
            row["evidence"] = str(evidence.relative_to(root))
            row["exit_code"] = done.returncode
            row["quota"] = bool(QUOTA.search((done.stdout or "") + (done.stderr or "")))
            try:
                measured = usage(done.stdout or "")
                row.update({k: v for k, v in measured.items() if k != "error"})
                counters = ("input", "output", "cache_read", "cache_write")
                row["usage_valid"] = (not measured.get("error", True)
                    and all(type(row[k]) is int and row[k] >= 0 for k in counters)
                    and tokens(row) > 0 and type(row["turns"]) is int and row["turns"] > 0)
                if not row["usage_valid"] and not row["detail"]:
                    row["detail"] = "missing or invalid measured model usage"
                successful = done.returncode == 0 and row["usage_valid"] and not row["quota"]
                if tank == "codex":
                    row["model"], row["effort"] = options["model"], options["effort"]
            except (ValueError, IndexError, AttributeError, TypeError) as error:
                row["detail"] = f"unreadable output: {error}"
            if done.returncode:
                row["detail"] = f"process exited {done.returncode}: {tail(done.stderr, 3)}"
        row["latency_ms"] = round((time.time() - started) * 1000)
        graded = sh(case["grade"], work, shell=True, env=env)
        row["grade_exit_code"] = graded.returncode
        if evidence is not None:
            (evidence / "grade-stdout.txt").write_text(graded.stdout or "")
            (evidence / "grade-stderr.txt").write_text(graded.stderr or "")
            meta = json.loads((evidence / "run.json").read_text())
            meta["grade_exit_code"] = graded.returncode
            (evidence / "run.json").write_text(json.dumps(meta, indent=2) + "\n")
        row["pass"] = successful and graded.returncode == 0
        return row
    finally:
        shutil.rmtree(work, ignore_errors=True)


def run_suite(ctx, tanks, runner=None):
    """Every case × rep for each tank, stopping at the cost cap or a quota message. Returns the new card."""
    cases, fails = load_cases(ctx.root)
    if fails:
        raise RuntimeError("; ".join(f.problem for f in fails))
    s = settings(ctx)
    if "codex" in tanks:
        try:
            codex_command("", **s["codex"])
            price = s["price"].get("codex", {})
            if not {"input", "output"} <= price.keys() or any(
                    type(v) not in (int, float) or not math.isfinite(v) or v < 0 for v in price.values()):
                raise ValueError("Codex tank requires finite input/output prices in [tanks.price.codex]")
            if type(s["max_cost_usd"]) not in (int, float) or not math.isfinite(s["max_cost_usd"]) or s["max_cost_usd"] <= 0:
                raise ValueError("Codex tank requires a positive finite max_cost_usd")
        except (ValueError, TypeError, AttributeError) as error:
            raise RuntimeError(str(error)) from error
    picked = [c for c in cases if not ctx.cases or c["id"] in ctx.cases]
    reps = s["reps"]
    rows, spent, stopped = [], 0.0, None
    for tank in tanks:
        for rep in range(1 if tank == "oracle" else reps):
            for case in picked:
                if stopped:
                    break
                row = run_one(ctx.root, case, tank, rep, runner, s["codex"] if tank == "codex" else None)
                rows.append(row)
                if row["cost_usd"] is None and tank != "oracle":
                    price = s["price"].get(tank) or {}
                    if price:
                        row["cost_usd"] = (row["input"] * price.get("input", 0) +
                            row["cache_read"] * price.get("cache_read", price.get("input", 0)) +
                            row["cache_write"] * price.get("cache_write", price.get("input", 0)) +
                            row["output"] * price.get("output", 0)) / 1e6
                        row["cost_source"] = "configured rates"
                spent += row["cost_usd"] or 0
                if row["quota"]:
                    stopped = f"quota message from {tank}"
                elif tank != "oracle" and not row.get("usage_valid"):
                    stopped = f"invalid usage from {tank}"
                elif tank != "oracle" and row["cost_usd"] is None:
                    stopped = f"unpriced usage from {tank}; configure tanks.price before continuing"
                elif spent >= s["max_cost_usd"]:
                    stopped = f"cost cap ${s['max_cost_usd']} reached"
    summaries = {t: summarize([r for r in rows if r["tank"] == t], 1 if t == "oracle" else reps) for t in tanks}
    against_shots(ctx, rows, summaries)
    expected = {t: len(picked) * (1 if t == "oracle" else reps) for t in tanks}
    ran = {t: sum(1 for r in rows if r["tank"] == t) for t in tanks}
    missing = sorted(set(s["agents"]) - set(summaries))
    complete = not stopped and not missing and len(picked) == len(cases) and ran == expected
    return {"complete": complete, "partial": not complete, "stopped": stopped or (
                f"missing runs: {', '.join(missing)}" if missing else
                None if len(picked) == len(cases) else f"--cases ran {len(picked)}/{len(cases)}"),
            "covers": covers_hash(ctx), "harness": harness(ctx), "cases": len(cases), "reps": reps,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "unmeasured": unmeasured(s["agents"], {r["tank"] for r in rows if r.get("usage_valid")}),
            "execution_mode": "injected-runner" if runner else "live-cli" if any(t != "oracle" for t in tanks) else "oracle-only",
            "runs": rows,
            "tanks": summaries}


def against_shots(ctx, rows, summaries):
    """Each paid tank's context shot and the share of its spend that re-reads it, plus the cached model spec."""
    import shots
    latest = shots.last_rows(ctx.root)
    for tank, summary in summaries.items():
        if tank == "oracle":
            continue
        mine = [r for r in rows if r["tank"] == tank]
        shot = (latest.get(tank) or {}).get("total")
        turns, total = sum(r["turns"] for r in mine), sum(tokens(r) for r in mine)
        summary["shot_tokens"] = shot
        summary["shot_share"] = round(min(1.0, shot * turns / total), 3) if shot and total else None
        if getattr(ctx, "kit", None) is not None:
            summary["model_spec"] = shots.model_spec(ctx.kit, tank)


def verdict(before, after):
    """keep only when pass rate holds or rises and tokens/pass drops by more than the spread."""
    if not before or before.get("tokens_per_pass") is None or after.get("tokens_per_pass") is None:
        return "baseline"
    spread = max(before.get("tokens_per_pass_spread", 0), after.get("tokens_per_pass_spread", 0))
    if after["pass_rate"] >= before["pass_rate"] and after["tokens_per_pass"] < before["tokens_per_pass"] - spread:
        return "keep"
    return "revert"


def ledger_rows(ctx, card):
    base = ctx.rail.get("base", "dev")
    shown = git(ctx.root, "show", f"{base}:{card_file(ctx.root)}")
    try:
        previous = json.loads(shown.stdout) if shown.returncode == 0 else {}
    except json.JSONDecodeError:
        previous = {}
    change = git_out(ctx.root, "log", "-1", "--format=%h %s") or "uncommitted"
    rows = []
    for tank, after in card["tanks"].items():
        if tank == "oracle":
            continue
        before = previous.get("tanks", {}).get(tank, {})
        fmt = lambda v: "—" if v is None else str(v)  # noqa: E731
        rows.append(f"| {card['ts'][:10]} | {change.replace('|', '/')} | {tank} | "
                    f"{fmt(before.get('pass_rate'))} → {after['pass_rate']} | "
                    f"{fmt(before.get('tokens_per_pass'))} → {fmt(after['tokens_per_pass'])} "
                    f"(± {after['tokens_per_pass_spread']}) | {verdict(before, after)} |")
    return rows


SAMPLE = ("tanks/cases.json", "tanks/fixtures/gate-red-test.sh", "tanks/prompts/gate-red-test.md",
          "tanks/oracle/gate-red-test.sh")


def write_sample(root):
    """The sample case, written under the project's tank home: a custom home rewrites the paths inside cases.json."""
    from base import template, write_new
    home = tanks_dir(root)
    for p in SAMPLE:
        text = template(p)
        if home != "tanks" and p.endswith(".json"):
            text = text.replace('"tanks/', f'"{home}/')
        write_new(root / (home + p[len("tanks"):]), text, 0o755 if p.endswith(".sh") else None)


class Tanks(Module):
    name, runs = "tanks", True

    def probe(self, ctx):
        _, fails = load_cases(ctx.root)
        return fails or card_fails(ctx, read_card(ctx.root))

    def apply(self, ctx):
        root = ctx.root
        ignored = ignore_action(root, [ARTIFACTS + "/"])
        if not (root / cases_file(root)).is_file():
            return ignored + [(f"write the sample rail-check case ({tanks_dir(root)}/)", lambda: write_sample(root))]
        _, fails = load_cases(root)
        if fails:
            return ignored
        card = read_card(root)
        measurable = [a for a in settings(ctx)["agents"] if a in ADAPTERS]
        hold = card and not card.get("partial") and card.get("covers") == covers_hash(ctx) and \
            card.get("harness") == harness(ctx)
        if hold and not ctx.paid:
            return ignored
        tanks = ["oracle"] + (measurable if ctx.paid else [])

        def run():
            try:
                new = run_suite(ctx, tanks)
            except RuntimeError as error:
                ctx.out(f"tanks: {error}")
                return
            if not ctx.paid and card:  # keep earlier paid results only while they still hold for these files
                for t, v in (card.get("tanks") or {}).items():
                    if t != "oracle" and card.get("covers") == new["covers"] and card.get("harness") == new["harness"]:
                        new["tanks"].setdefault(t, v)
            (root / card_file(root)).parent.mkdir(parents=True, exist_ok=True)
            (root / card_file(root)).write_text(json.dumps(new, indent=2, sort_keys=True) + "\n")
            if ctx.paid:
                path = root / LEDGER
                old = path.read_text() if path.is_file() else "# Tanks\n\n" + LEDGER_HEADER
                path.write_text(old + "".join(r + "\n" for r in ledger_rows(ctx, new)))
        return ignored + [(f"run {', '.join(tanks)} on {cases_file(root)}" + ("" if ctx.paid else " ($0; paid tanks need --paid)"), run)]

    def report(self, ctx):
        card = read_card(ctx.root)
        if not card:
            return []
        lines = []
        for tank, t in card.get("tanks", {}).items():
            per = "—" if t.get("tokens_per_pass") is None else f"{t['tokens_per_pass']} tokens/pass ± " \
                                                              f"{t.get('tokens_per_pass_spread', 0)}"
            cost = "—" if t.get("cost_usd") is None else f"${t['cost_usd']}"
            share = f" · shot {t['shot_tokens']} = {round(100 * t['shot_share'])}% of spend" \
                if t.get("shot_share") is not None else ""
            lines.append(f"tank: {tank} · pass {t.get('pass_rate')} · {per} · {cost}{share}")
        if card.get("unmeasured"):
            lines.append("tank: unmeasured " + "; ".join(f"{k} ({v})" for k, v in card["unmeasured"].items()))
        return lines


if __name__ == "__main__":
    if sys.argv[1:] != ["--verify-codex"]:
        print("usage: python3 tokens.py --verify-codex", file=sys.stderr)
        sys.exit(2)
    problems = codex_evidence(Path.cwd())
    for problem in problems:
        print(f"FAIL: codex evidence: {problem}")
    if not problems:
        print("ok: codex evidence: current real CLI cases and repetitions verified")
    sys.exit(bool(problems))
