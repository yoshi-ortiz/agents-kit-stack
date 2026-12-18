"""preachgate: stop a claim that a behavior is enforced when `coverage.py` says nothing observes it.

  python3 preachgate.py < stop-event.json   Stop hook: prints {"decision":"block","reason":...} once per stop, in a campus
  python3 preachgate.py runbooks            per runbook: `logic` when every gate has a check, else `prose`; exit 1 while any is prose
  python3 preachgate.py log < stop-event    Stop hook, log only: one line per turn that says done with nothing run after its last change
  python3 preachgate.py replay FILE...      the same check over saved transcripts, at no model cost
  python3 preachgate.py scan FILE...        one `preach: FILE:LINE <name> <sentence>` per claim, exit 1 when any
A claim is a sentence that pairs an enforcement word with the name of a term, rule, role or model row whose observable is
`none`. Code fences, inline code and quoted text are skipped. Stdlib, no model.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coverage  # noqa: E402
import oragate  # noqa: E402

# The proof ladder: a claim may stand only as high as the row's proof. none < observed (a detector reads it) < gated (a hook
# enforces it and is registered) < conclusive (a kept cooking verdict beats the noise floor).
LEVELS = {"none": 0, "observed": 1, "gated": 2, "conclusive": 3}
NEED = ((re.compile(r"\b(proven|guaranteed|cures?|deterministic(?:ally)?)\b", re.I), 3),
        (re.compile(r"\b(enforced|enforces|gated|gates|(?<!never )(?<!not )blocks|blocked at|never tolerated|implemented|installed)\b", re.I), 2))
SKIP = re.compile(r"```.*?```|`[^`\n]*`|\"[^\"\n]*\"", re.S)
KINDS = ("rule", "role", "model")  # plus the terms scoped `observer`: a plain noun like Owner or Campus is not a behavior
MIN = 4  # a shorter name ("Id", "Pit") matches ordinary words


UNWIRED = {"Dementia": "drift_gate.py", "Cooking": "cooking.py"}  # a claim that a hook enforces it holds only while that script is registered


def wired(script, root=None):
    """True when a hook or settings file under the repo or the home directory names the script."""
    root = Path(root or Path(__file__).resolve().parents[3])
    files = [*root.glob(".claude/settings*.json"), root / ".codex/hooks.json", *root.glob(".git/hooks/*"), Path.home() / ".claude/settings.json"]
    return any(f.is_file() and script in f.read_text(errors="ignore") for f in files)


def claims(text, rows, wired=wired, kept=()):
    """[(row name, sentence)] for each claim stronger than its row's proof: the row is unobserved, its hook is not wired, or no kept verdict backs it."""
    proof = {n: 2 if wired(script) else 1 for n, script in UNWIRED.items()}  # these name a hook, so they stand at gated when it is wired
    for r in rows:
        if r["kind"] in KINDS or r.get("scope") == "observer":
            proof.setdefault(r["name"], LEVELS["none" if r["observable"] == "none" else "observed"])
    out = []
    for s in re.split(r"(?<=[.!?])\s+|\n+", SKIP.sub(" ", text)):
        need = next((lvl for rx, lvl in NEED if rx.search(s)), 0)
        out += [(n, s.strip()) for n, have in proof.items() if len(n) >= MIN and need > (3 if n in kept else have)
                and re.search(rf"\b{re.escape(n)}\b", s, re.I)]
    return out


def runbooks(rows):
    """{runbook file: (gates with a compiled check, gates in all)} from the `fence:` rows of the coverage table."""
    out = {}
    for r in rows:
        if r["kind"] == "fence":
            f = r["name"].rsplit("#", 1)[0]  # a fence row is named `path#n`
            ok, n = out.get(f, (0, 0))
            out[f] = (ok + (r["observable"] != "none"), n + 1)
    return out


def prose_runbooks(rows):
    """The runbooks with a gate no check reads: dementia prose, not behavioral logic."""
    return sorted(f for f, (ok, n) in runbooks(rows).items() if ok < n)


def verdict(event, rows):
    """The block reason, or '' when the stop may proceed."""
    if event.get("stop_hook_active") or not oragate.in_campus(event.get("cwd", ".")):
        return ""
    found = claims(oragate.last_text(event.get("transcript_path", "")), rows)
    if not found:
        return ""
    names = ", ".join(sorted({n for n, _ in found}))
    prose = prose_runbooks(rows)
    return (f"Not proven: {names} has less proof than the claim needs (coverage.py and the hooks). Say it is a proposal or name the ticket "
            f"that builds the check, then answer again. {len(prose)} runbook(s) still in prose; list them with `python3 skills/fix/scripts/preachgate.py runbooks`.")


# done without proof (poka-yoke): a claim of done needs something run after the last change
# a claim states a result: a verdict that opens the line, a subject that is done, or a first person that did it
DONE_WORDS = re.compile(
    r"(^[\W_]*(?:\*\*)?(?:[\w ]{0,20}:\s*)?(?:done|fixed|shipped|verified)\b(?=[\s*]*(?:[.,:;!—-]|$)))"
    r"|(\b(?:is|are|it's|both|all|halves|now|i|we)\b(?:\s+[\w'-]+){0,2}?\s+(?:done|fixed|shipped|verified|live now)\b(?!\s+(?:it|that|what|overhead|startup|envelope)))"
    r"|(\b(?:tests?|checks?|gates?|verify|audit|suite|it|they|tree)\b[^.]{0,20}?\b(?:pass|passes|passed)\b(?!\s+(?:that|it|to|the|this)\b))"
    r"|(\bnow passes\b|\bworks now\b|\bnow works\b)", re.I)
NOT_A_CLAIM = re.compile(r"\b(not|never|nothing|none|no|cannot|can't|isn't|aren't|wasn't|didn't|don't|if|when|once|until|before|will|would|should|must|may|might|whether|to be)\b|\?\s*$|^TLDR", re.I)
RUNS = re.compile(r"(_test\.py|\btest_|-m (unittest|pytest)|\bpytest\b|\bnpm (run )?test\b|\bnode\s+\S+\.m?js\b|\bcurl\b|--check\b|\bcargo test\b|\bgo test\b)")
CHANGES = re.compile(r"(\bsed -i\b|write_text\(|\bcat\s*>|>\s*\S+\.(py|js|md|css|html|toml|json|csv)\b|\bgit (checkout|reset|mv|rm)\b)")
LOG = Path.home() / ".claude" / "preach-log.jsonl"


def turns(path):
    """[{text, tools: [(name, command)], tokens_in, tokens_out}] per owner turn of a transcript."""
    out, cur, seen = [], None, set()
    try:
        lines = Path(path).read_text(errors="ignore").splitlines()
    except OSError:  # a new session has no transcript yet
        return out
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        msg = row.get("message") or {}
        content = msg.get("content")
        if row.get("type") == "user":
            if isinstance(content, str) or any(c.get("type") == "text" for c in content or [] if isinstance(c, dict)):
                cur = {"text": "", "tools": [], "tokens_in": 0, "tokens_out": 0}
                out.append(cur)
        elif row.get("type") == "assistant" and cur is not None:
            use = msg.get("usage") or {}
            if msg.get("id") not in seen:  # one response is logged once, however many blocks it has
                seen.add(msg.get("id"))
                cur["tokens_in"] += sum(use.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
                cur["tokens_out"] += use.get("output_tokens") or 0
            for c in content if isinstance(content, list) else []:
                if c.get("type") == "text":
                    cur["text"] = c.get("text", "")  # the last text is the reply
                elif c.get("type") == "tool_use":
                    cur["tools"].append((c.get("name", ""), str((c.get("input") or {}).get("command", ""))))
    return out


def unbacked(turn):
    """The sentences of the reply that claim done, when nothing ran after the turn's last change."""
    ran = False
    for name, command in turn["tools"]:
        if name in ("Edit", "Write", "NotebookEdit"):
            ran = False
        elif name == "Bash":
            changed, tested = CHANGES.search(command), list(RUNS.finditer(command))
            ran = bool(tested) and (not changed or tested[-1].start() > changed.start()) or (ran and not changed)
        elif "browser" in name.lower() or "chrome" in name.lower():
            ran = True
    if ran:
        return []
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", SKIP.sub(" ", turn["text"])) if DONE_WORDS.search(s) and not NOT_A_CLAIM.search(s.strip())]


def record(event, log=LOG):
    """Append one line for a turn that claims done without proof. Log only: always returns '' so nothing is ever blocked."""
    if not oragate.in_campus(event.get("cwd", ".")):
        return ""
    try:
        last = turns(event.get("transcript_path", ""))[-1]
    except (OSError, IndexError):
        return ""
    found = unbacked(last)
    if found:
        log = Path(log)
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a") as f:
            f.write(json.dumps({"session": event.get("session_id", ""), "claims": [c[:200] for c in found], "tokens_in": last["tokens_in"], "tokens_out": last["tokens_out"]}) + "\n")
    return ""


def main(argv):
    if argv[:1] == ["log"]:
        record(json.load(sys.stdin))
        return 0
    if argv[:1] == ["replay"]:
        total = replies = 0
        for f in argv[1:]:
            for t in turns(f):
                replies += bool(t["text"])
                for c in unbacked(t)[:1]:
                    total += 1
                    print(f"unbacked: {Path(f).stem[:8]} {c[:110]}")
        print(f"turns with a reply: {replies}  flagged: {total}")
        return 0
    root = Path(__file__).resolve().parents[3]
    rows = coverage.table(root)
    if argv[:1] == ["runbooks"]:
        for f, (ok, n) in sorted(runbooks(rows).items()):
            print(f"{'logic' if ok == n else 'prose':5} {ok}/{n} gates checked  {f}")
        return 1 if prose_runbooks(rows) else 0
    if argv[:1] == ["scan"]:
        hits = 0
        for f in argv[1:]:
            for i, line in enumerate(Path(f).read_text().splitlines(), 1):
                for n, s in claims(line, rows):
                    print(f"preach: {f}:{i} {n}: {s[:120]}")
                    hits += 1
        return 1 if hits else 0
    why = verdict(json.load(sys.stdin), rows)
    if why:
        print(json.dumps({"decision": "block", "reason": why}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
