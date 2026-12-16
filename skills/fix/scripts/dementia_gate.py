"""dementia_gate: the deterministic lever for the five-pillar Dementia Gate (context/dementia-gate.md).

One data shape (GateResult) and pure checks over:
  1. Harness-native context, env isolation & quantum-clean cure (LAB + campus, per vendor harness)
  2. Tank thresholds (85, 89, 95 via tankgate) + 15-minute CEO progress reports (minimize-reader-load)
  3. Thread autonomy: no bubbling, no detached/misplaced sessions, CEO spawns on its campus (via jump)
  4. Never block on the human unless `board:<topic>:` or `summon:<topic>:` from closed allowlists
  5. Persona vs. proof: no patronizing/softening language substituting for evidence (via watch)

CLI: python3 skills/fix/scripts/dementia_gate.py --root <dir> --agent <claude-code|codex|antigravity>
"""
from dataclasses import dataclass
import json
from pathlib import Path
import re
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contracts  # noqa: E402
import jump  # noqa: E402
import tankgate  # noqa: E402
import watch  # noqa: E402

SLANG = ("cooking", "align", "consult", "food quality", "coach")
TANK_THRESHOLDS = tankgate.DEFAULT_LEVELS  # (79, 89, 95), read as 80, 90, 95
CEO_REPORT_SECONDS = 900  # 15 minutes
CODEX_MAX_BYTES = 32_768
BOARD_TOPICS = ("scope", "budget", "pivot", "conflict")
SUMMON_TOPICS = ("hardware", "secret", "deploy", "stop", "choice")
HUMAN_BLOCK_PREFIXES = ("board:", "summon:")
TRUSTED_REPO = re.compile(r"Trusted repo\**:\s*(/\S+)")
HARNESS_FILES = {
    "claude-code": ("CLAUDE.md", ".claude/rules/babysitter.md", ".claude/rules/learnings.md"),
    "codex": ("AGENTS.md",),
    "antigravity": ("GEMINI.md", ".agents/hooks.json"),
}


@dataclass(frozen=True)
class GateResult:
    ok: bool
    issues: tuple[str, ...] = ()
    cure: str = ""
    warnings: tuple[str, ...] = ()


def check_claude_env_isolation(root, settings_path=None):
    """Detect foreign repo paths in user-level ~/.claude/settings.json autoMode without mutating user files."""
    path = Path(settings_path) if settings_path else Path.home() / ".claude/settings.json"
    try:
        env_lines = ((json.loads(path.read_text()).get("autoMode") or {}).get("environment")) or []
    except (OSError, ValueError, AttributeError):
        return ()
    here = Path(root).resolve()
    warnings = []
    for line in env_lines:
        m = TRUSTED_REPO.search(str(line))
        if m:
            foreign = Path(m.group(1).rstrip("),.")).resolve()
            if foreign != here and not str(here).startswith(str(foreign) + "/"):
                warnings.append(
                    f"env isolation: `{path}` autoMode names `{foreign}`; move repo-specific autoMode rules to `{foreign}/.claude/settings.local.json`"
                )
    return tuple(warnings)


def audit_harness(root, agent, user_settings=None):
    """Verify quantum-clean context files for `agent` per vendor convention."""
    root = Path(root)
    if agent not in HARNESS_FILES:
        return GateResult(False, (f"harness: unknown agent `{agent}` (expected {', '.join(HARNESS_FILES)})",))
    issues = []
    for rel in HARNESS_FILES[agent]:
        p = root / rel
        if not p.is_file():
            issues.append(f"harness ({agent}): missing `{rel}` · fix: run bigbang to align vendor context")
            continue
        text = p.read_text()
        if rel in ("CLAUDE.md", "GEMINI.md") and "@AGENTS.md" not in text:
            issues.append(f"harness ({agent}): `{rel}` does not `@AGENTS.md`")
        if rel.startswith(".claude/rules/") and not any(l.strip().startswith("@") for l in text.splitlines()):
            issues.append(f"harness ({agent}): `{rel}` has no `@`-import")
    agents_md = root / "AGENTS.md"
    if agents_md.is_file() and agents_md.stat().st_size > CODEX_MAX_BYTES:
        issues.append(f"harness ({agent}): `AGENTS.md` exceeds 32 KiB Codex cap")
    warnings = check_claude_env_isolation(root, user_settings) if agent == "claude-code" else ()
    cure = "quantum clean: run bigbang to align harness context, then start fresh on `shot ROADMAP.md`" if issues else ""
    return GateResult(not issues, tuple(issues), cure, warnings)


def ceo_report_status(last_report_ts, now=None, open_tickets=0):
    """A CEO with open tickets reports progress at least every 15 minutes."""
    if open_tickets <= 0:
        return GateResult(True)
    now = time.time() if now is None else now
    if last_report_ts is None:
        return GateResult(False, ("ceo report: no progress brief recorded while tickets are open (cadence: 15 min)",))
    elapsed = now - last_report_ts
    if elapsed >= CEO_REPORT_SECONDS:
        return GateResult(False, (f"ceo report: {int(elapsed // 60)} min since last brief (limit: 15 min, {open_tickets} open)",))
    return GateResult(True)


def check_reader_load(brief_text):
    """Enforce minimize-reader-load on a CEO brief: 2-5 flat bullets, result first, measured tank, no patronizing."""
    lines = [l for l in brief_text.splitlines() if l.strip()]
    issues = []
    if not lines:
        return GateResult(False, ("reader load: empty brief",))
    if not lines[0].lstrip().startswith("- "):
        issues.append("reader load: prose preamble before first bullet (result must come first)")
    bullets = [l for l in lines if l.startswith("- ")]
    nested = [l for l in lines if l.startswith("  - ") or l.startswith("\t- ")]
    if not (2 <= len(bullets) <= 5):
        issues.append(f"reader load: {len(bullets)} top-level bullet(s) (must be 2 to 5)")
    if nested:
        issues.append("reader load: nested bullets add layers; flatten to one glance")
    low = brief_text.lower()
    if "tank" not in low and "sin medir" not in low:
        issues.append("reader load: missing measured `tank:` line (or `sin medir`)")
    hits = watch.patronizing_hits(brief_text)
    if hits:
        issues.append(f"persona vs proof: patronizing phrasing [{hits[0][0]}] (`{hits[0][1]}`) corrupts plain reporting")
    return GateResult(not issues, tuple(issues))


def prefix_topic_error(text):
    """Validate explicit `board:` or `summon:` topic against closed allowlists; None when valid or unprefixed."""
    low = (text or "").strip().lower()
    for prefix, allowed in (("board:", BOARD_TOPICS), ("summon:", SUMMON_TOPICS)):
        if low.startswith(prefix):
            rest = low[len(prefix):].strip()
            head = rest.split(":", 1)[0].strip() if ":" in rest else ""
            if head and head in allowed:
                return None
            if not head and any(re.search(rf"\b{t}\b", rest) for t in allowed):
                return None
            return f'`{prefix}` ask must name an allowed topic ({", ".join(allowed)}), such as `{prefix}{allowed[0]}: ...`'
    return None


def check_human_block(ask):
    """Never block on the human unless `board:<topic>:` or `summon:<topic>:` from the closed allowlists."""
    text = (ask or "").strip()
    if not text:
        return GateResult(True)
    if contracts.DECIDED.search(text):
        return GateResult(False, (f'human block: "{text[:80]}" asks permission on a decided step; proceed autonomously',))
    if not text.lower().startswith(HUMAN_BLOCK_PREFIXES):
        return GateResult(False, (f'human block: "{text[:80]}" must open with `board:` ({", ".join(BOARD_TOPICS)}) or `summon:` ({", ".join(SUMMON_TOPICS)})',))
    topic_err = prefix_topic_error(text)
    if topic_err:
        return GateResult(False, (f"human block: {topic_err}",))
    return GateResult(True)


def evaluate(root, agent, sessions=(), campus_cwd=None, open_tickets=0, last_report_ts=None, now=None, ask="", brief_text=""):
    """Run all five Dementia Gate pillars and return one consolidated GateResult."""
    harness = audit_harness(root, agent)
    issues = list(harness.issues)
    if sessions and campus_cwd:
        issues.extend(jump.tree_breaches(sessions, campus_cwd))
    if open_tickets > 0 and last_report_ts is not None:
        issues.extend(ceo_report_status(last_report_ts, now=now, open_tickets=open_tickets).issues)
    if brief_text:
        issues.extend(check_reader_load(brief_text).issues)
    if ask:
        issues.extend(check_human_block(ask).issues)
    cure = "quantum jump cure: align rail + harness context, start fresh CEO on campus (`shot ROADMAP.md`), never detach" if issues else ""
    return GateResult(not issues, tuple(issues), cure, harness.warnings)


def guardrail_coverage(root):
    """REF-21: every `skills/fix/scripts/*_test.py` sits in `test`, `[burndown] select`, and `REF-10`,
    and every gate script under `skills/fix/scripts/` is imported or tested by a `*_test.py`."""
    import tomllib
    root = Path(root)
    rail = tomllib.loads((root / "guardrail.toml").read_text())
    cmds = {
        "test": str(rail.get("test") or ""),
        "[burndown] select": str((rail.get("burndown") or {}).get("select") or ""),
        "REF-10": str((rail.get("evidence") or {}).get("REF-10") or ""),
    }
    scripts_dir = root / "skills/fix/scripts"
    test_files = sorted(scripts_dir.glob("*_test.py"))
    issues = []
    for tf in test_files:
        rel = tf.relative_to(root).as_posix()
        for label, cmd in cmds.items():
            if rel not in cmd:
                issues.append(f"guardrail.toml `{label}` is missing `{rel}`")
    test_corpus = "\n".join(tf.read_text() for tf in test_files)
    for py in sorted(scripts_dir.glob("*.py")):
        if py.name.endswith(("_test.py", "_replay.py")):
            continue
        stem = py.stem
        if not (scripts_dir / f"{stem}_test.py").is_file() and not re.search(
            rf'\bimport\s+{re.escape(stem)}\b|\bfrom\s+{re.escape(stem)}\s+import\b|spec_from_file_location\(\s*["\']{re.escape(stem)}["\']',
            test_corpus,
        ):
            issues.append(f"gate script `{py.name}` has no test file or test import in skills/fix/scripts/*_test.py")
    return GateResult(not issues, tuple(issues))


def main(argv, out=print):
    root, agent = ".", "claude-code"
    i = 0
    while i < len(argv):
        if argv[i] == "--root" and i + 1 < len(argv):
            root, i = argv[i + 1], i + 2
        elif argv[i] == "--agent" and i + 1 < len(argv):
            agent, i = argv[i + 1], i + 2
        else:
            i += 1
    res = audit_harness(root, agent)
    for w in res.warnings:
        out(f"warn: {w}")
    if res.ok:
        out(f"ok: dementia-gate ({agent}) · tanks {'/'.join(map(str, tankgate.levels()))} · report {CEO_REPORT_SECONDS // 60}m")
        return 0
    for issue in res.issues:
        out(f"FAIL: {issue}")
    if res.cure:
        out(f"cure: {res.cure}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
