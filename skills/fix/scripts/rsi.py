"""rsi: closed-loop auto-healing reinforcement learning engine (SPEC.md Reward + draft/learnings.md weights).

Closes the four gaps in the LAB's RSI loop with one owner and zero circular imports:
  1. Reward scoring: exact SPEC.md lexicographic Reward(goliath_burn, waste, breach) with keep/revert decision
  2. Weight updates: scans `.harness/pushback.jsonl` for rules recurring across sessions not yet in `draft/learnings.md`
     and emits (or `--apply`s atomically) canonical `L-<n>` CSV rows auto-loaded by `.claude/rules/learnings.md`
  3. Expiry gate: runs `cooking.audit()` so expired `provisional` records trigger `revert` instead of silently rotting

CLI:
  python3 skills/fix/scripts/rsi.py --audit [--root DIR]
  python3 skills/fix/scripts/rsi.py --apply [--root DIR]
"""
import csv
from dataclasses import dataclass
from datetime import date
import io
import json
import os
from pathlib import Path
import re
import sys
import threading

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cooking  # noqa: E402

PUSHBACK_LEDGER = ".harness/pushback"  # a folder: one file per session
LEARNINGS_PATH = "draft/learnings.md"
CSV_BLOCK = re.compile(r"(```csv\n)(.*?)(```)", re.S)


@dataclass(frozen=True)
class Reward:
    goliath_burn: float
    waste: float
    breach: str = "none"

    @property
    def is_zero(self):
        return self.breach.strip().lower() != "none"

    def beats(self, baseline):
        """True iff this episode strictly improves on `baseline` under SPEC.md's ordered reward."""
        if self.is_zero:
            return False
        if baseline.is_zero:
            return True
        if self.goliath_burn < baseline.goliath_burn:
            return True
        return self.goliath_burn == baseline.goliath_burn and self.waste < baseline.waste


@dataclass(frozen=True)
class LearningProposal:
    rule: str
    sessions: tuple[str, ...]
    learning_id: str
    csv_row: str


@dataclass(frozen=True)
class RsiReport:
    decision: str  # "clean" | "heal" | "revert" | "keep"
    proposals: tuple[LearningProposal, ...] = ()
    expired: tuple[str, ...] = ()


def atomic_write(path, text):
    path = Path(path)
    tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}.{threading.get_ident()}")
    tmp.write_text(text)
    os.replace(tmp, path)


def evaluate_episode(baseline, current):
    """Return `keep` when `current` beats `baseline` with no breach, else `revert`."""
    return "keep" if current.beats(baseline) else "revert"


def parse_learnings(path):
    """Return (existing_rules: set[str], next_id: int) from the CSV block in `draft/learnings.md`."""
    p = Path(path)
    if not p.is_file():
        return set(), 1
    m = CSV_BLOCK.search(p.read_text())
    if not m:
        return set(), 1
    rules, max_n = set(), 0
    for row in csv.DictReader(io.StringIO(m.group(2))):
        rule = (row.get("rule") or "").strip()
        if rule:
            rules.add(rule)
        lid = (row.get("id") or "").strip()
        if lid.startswith("L-") and lid[2:].isdigit():
            max_n = max(max_n, int(lid[2:]))
    return rules, max_n + 1


def _normalize_rule(raw_rule):
    """Normalize `watch.rule_key` (`sabotage:closing-ask` -> `closing-ask`, `pushback` -> `repeat-pushback`)."""
    if raw_rule == "pushback":
        return "repeat-pushback"
    return raw_rule.split(":", 1)[1] if ":" in raw_rule else raw_rule


def propose_learnings(ledger_path, learnings_path, min_sessions=2):
    """Find rules hit across >= `min_sessions` distinct sessions that are absent from `draft/learnings.md`."""
    import watch
    p = Path(ledger_path)
    by_rule = {}
    for row in watch.history_rows(p):
        sid = str(row.get("session") or "")
        for raw in row.get("rules") or ():
            rule = _normalize_rule(str(raw))
            by_rule.setdefault(rule, [])
            if sid and sid not in by_rule[rule]:
                by_rule[rule].append(sid)
    existing, next_n = parse_learnings(learnings_path)
    proposals = []
    for rule in sorted(by_rule):
        sessions = tuple(by_rule[rule])
        if len(sessions) >= min_sessions and rule not in existing:
            lid = f"L-{next_n}"
            next_n += 1
            buf = io.StringIO()
            csv.writer(buf, lineterminator="").writerow([
                lid,
                rule,
                f"recurring rule `{rule}` observed across {len(sessions)} sessions",
                f"watch.py / pits.py ({rule})",
                "candidate: add PreToolUse gate or cold-run test",
                f"sessions:{','.join(sessions[:3])}",
                "candidate",
            ])
            proposals.append(LearningProposal(rule, sessions, lid, buf.getvalue()))
    return tuple(proposals)


def apply_proposals(learnings_path, proposals):
    """Atomically append unrecorded `LearningProposal` rows into `draft/learnings.md`. Idempotent."""
    if not proposals:
        return 0
    path = Path(learnings_path)
    text = path.read_text()
    m = CSV_BLOCK.search(text)
    if not m:
        raise ValueError(f"{path} has no ```csv block")
    existing, _ = parse_learnings(path)
    new_rows = [p.csv_row for p in proposals if p.rule not in existing]
    if not new_rows:
        return 0
    body = m.group(2).rstrip("\n") + "\n" + "\n".join(new_rows) + "\n"
    updated = text[:m.start(2)] + body + text[m.end(2):]
    atomic_write(path, updated)
    return len(new_rows)


def audit(root=".", today=None, min_sessions=2):
    """Run the full closed-loop RSI audit over pushback ledger, learnings weights, and cooking expirations."""
    root = Path(root)
    proposals = propose_learnings(root / PUSHBACK_LEDGER, root / LEARNINGS_PATH, min_sessions=min_sessions)
    expired = tuple(cooking.audit(root, today=today or date.today()))
    if expired:
        decision = "revert"
    elif proposals:
        decision = "heal"
    else:
        decision = "clean"
    return RsiReport(decision=decision, proposals=proposals, expired=expired)


def obsolete_context(root=".", index_file="AGENTS.md", read_files=(), cited_files=()):
    """Indexed local markdown links under `index_file` missing from both `read_files` and `cited_files`."""
    index_path = Path(root) / index_file
    if not index_path.is_file():
        return []
    seen_read = {str(Path(p).as_posix()) for p in read_files}
    seen_cited = {str(Path(p).as_posix()) for p in cited_files}
    out = []
    for m in re.finditer(r"\[[^\]]+\]\(([^)#\s]+\.md)\)", index_path.read_text(errors="replace")):
        target = m.group(1)
        if "://" in target or target in out:
            continue
        if target not in seen_read and target not in seen_cited:
            out.append(target)
    return out


def main(argv, out=print):
    root, do_apply = ".", False
    i = 0
    while i < len(argv):
        if argv[i] == "--root" and i + 1 < len(argv):
            root, i = argv[i + 1], i + 2
        elif argv[i] == "--apply":
            do_apply, i = True, i + 1
        elif argv[i] == "--audit":
            i += 1
        else:
            i += 1
    rep = audit(root)
    if do_apply and rep.proposals:
        added = apply_proposals(Path(root) / LEARNINGS_PATH, rep.proposals)
        out(f"rsi: promoted {added} candidate learning(s) to {LEARNINGS_PATH}")
        return 0
    if rep.decision == "clean":
        out("ok: rsi · no unpromoted repeat breaches and no expired provisional records")
        return 0
    for prop in rep.proposals:
        out(f"heal: rsi: promote {prop.learning_id} `{prop.rule}` ({len(prop.sessions)} sessions) -> {prop.csv_row}")
    for exp in rep.expired:
        out(f"revert: rsi: {exp}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
