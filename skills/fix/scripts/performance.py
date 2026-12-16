"""performance: one verdict per behavior the owner named, read from real files and logs, never from a claim.

  python3 performance.py        a table: area, verdict, evidence, what is missing  (exit 1 when an area is broken)
  python3 performance.py --codex FILE...   read-only comparison measures for a set of saved Codex transcripts
Verdicts follow the repo's own ladder: proven = a check ran on real data and passed; structural = the files are sound but nothing ran on
real work yet; unproven = nothing here shows it. Conclusive (a kept cooking verdict beating the noise floor) is not claimed here. Stdlib.
"""
import csv
import io
import json
import re
import subprocess
import sys
import time
import tomllib
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "skills/kit/bigbang"))
import facepalm  # noqa: E402


def manifests(root=ROOT):
    """Each domain manifest in draft/domains.csv exists, parses and passes the kit's own manifest checks."""
    import scaffold
    names = sorted({n for r in csv.DictReader(io.StringIO((Path(root) / "draft/domains.csv").read_text())) for n in r["manifests"].split()})
    bad = []
    for n in names:
        p = Path(root) / f"skills/kit/domains/{n}.toml"
        if not p.is_file():
            bad.append(f"{n}: no manifest file")
            continue
        fails = scaffold.manifest_fails(n, tomllib.loads(p.read_text()))
        bad += [f"{n}: {getattr(f, 'msg', f)}" for f in fails]
    if bad:
        return "broken", "; ".join(bad[:3]), "fix the manifest the kit names"
    import manifest_run
    results = {n: manifest_run.run(n, root) for n in names}
    v, why = manifest_run.verdict(manifest_run.judge(results))
    return (v if v != "proven" else "proven"), f"{len(names)} parse; {why}", "" if v == "proven" else "run the steps that need the network (astro: npx create-astro) on a machine that may"


def personas(root=ROOT):
    """All four characters, one detector each, loaded for every exec through the same rule, with no persona that belongs to one role."""
    text = (Path(root) / "skills/suite/babysitting/personalities.md").read_text()
    rows = list(csv.DictReader(io.StringIO(re.search(r"```csv\n(.*?)```", text, re.S).group(1))))
    names = {r["character"] for r in rows}
    gaps = []
    if names != {"Golden Retriever", "Snob", "Poka-Yoke", "Subservient"}:
        gaps.append(f"characters are {sorted(names)}")
    gaps += [f"{r['character']}: detector {r['detector']} missing" for r in rows if not (Path(root) / r["detector"]).is_file()]
    if "babysitter.md" not in (Path(root) / ".claude/rules/babysitter.md").read_text():
        gaps.append("the always-loaded rule does not import babysitter.md")
    if "personalities.md" not in (Path(root) / "skills/suite/babysitting/babysitter.md").read_text():
        gaps.append("babysitter.md does not link personalities.md")
    team = (Path(root) / "draft/team.csv").read_text().splitlines()[0].split(",")
    if any("persona" in c or "character" in c for c in team):
        gaps.append("team.csv gives a role its own persona")
    if gaps:
        return "broken", "; ".join(gaps[:3]), "make every exec wear the same four"
    import glob
    import os
    import persona_replay
    files = glob.glob(os.path.expanduser("~/.claude/projects/-Users-bebote-pro-Development-cyber-skills/*.jsonl"))
    verdict, why = persona_replay.verdict(*persona_replay.split(files)) if files else ("unproven", "no transcripts to replay")
    return verdict if verdict == "measured" else "structural", f"{len(rows)} characters, one loaded rule for every exec; held-out replay: {why}", "closing asks (Golden Retriever) are the character that does not hold: see the rate" 


def vendors(spec, home=Path.home()):
    """Each vendor's cached release docs and model spec exist and are younger than max_age_days."""
    limit, problems, fine = spec.get("max_age_days", 7), [], 0
    for name, v in spec.items():
        if not isinstance(v, dict) or not v.get("agents") or not (v.get("models") or v.get("docs")):  # a vendor with nothing to cache is not stale
            continue
        meta = Path(home) / ".cache/kit/vendors" / name / "meta.json"
        if not meta.is_file():
            problems.append(f"{name}: no cache")
            continue
        info = json.loads(meta.read_text())
        age = (time.time() - info["fetched"]) / 86400
        if age > limit or not info.get("models"):
            problems.append(f"{name}: {age:.0f} days old (limit {limit})" if age > limit else f"{name}: no model spec")
            continue
        ids = " ".join(m.get("id", "") for m in info["models"]).lower()
        docs = (Path(home) / ".cache/kit/vendors" / name / "docs.txt")
        docs = docs.read_text(errors="ignore").lower() if docs.is_file() else ""
        gone = []
        for tier, words in (v.get("tiers") or {}).items():
            if not any(w.lower() in ids for w in words):
                gone.append(f"{tier} ({'/'.join(words)}: " + ("only the docs mention it" if any(w.lower() in docs for w in words) else "not in the docs either") + ")")
        if gone:
            problems.append(f"{name}: not in the model list: {'; '.join(gone)}")  # the harness names a model the released model list does not show
        else:
            fine += 1
    if problems:
        stale = any("days old" in x or "no cache" in x or "no model spec" in x for x in problems)
        return "unproven", ("stale or missing: " if stale else "") + "; ".join(problems), ("refresh the vendor caches (shots refresh) and rerun" if stale else "your call: confirm those tiers with the vendor, or change them in skills/kit/bigbang/vendors.toml")
    if not fine:
        return "unproven", "no vendor has a docs or model source to check", "add a source to skills/kit/bigbang/vendors.toml"
    return "proven", f"{fine} vendor caches fresh; every tier the harness names resolves to a cached model", ""


def quantum(home=Path.home(), dirty=None, bad_subjects=None):
    """A jump is logged on real work, the tree is committed, and the recent commit subjects are clean."""
    log = Path(home) / ".claude/jumps.jsonl"
    jumps = len([l for l in log.read_text().splitlines() if l.strip()]) if log.is_file() else 0
    if jumps == 0:
        return "unproven", "no quantum jump was ever logged", "run a jump on a campus with a committed roadmap"
    if dirty or bad_subjects:
        return "unproven", f"{jumps} jumps logged, but {dirty} uncommitted files and {bad_subjects} commit subjects the hygiene gate refuses", "commit or discard the tree, fix the subjects"
    return "proven", f"{jumps} jumps logged, tree clean, subjects clean", ""


def git_state(root=ROOT):
    import versiongate
    dirty = len(subprocess.run(["git", "-C", str(root), "status", "--porcelain"], capture_output=True, text=True).stdout.splitlines())
    subjects = subprocess.run(["git", "-C", str(root), "log", "-10", "--format=%s"], capture_output=True, text=True).stdout.splitlines()
    return dirty, sum(bool(versiongate.check_commit_msg(s)) for s in subjects)


def facepalms(root=ROOT):
    c = facepalm.count(root)
    verdict, why = facepalm.verdict(c)
    return ({"learned": "proven", "repeating": "broken"}.get(verdict, "unproven"), why, "" if verdict == "learned" else "keep logging; each needs a rule, none may repeat")


def render(rows):
    w = max(len(r[0]) for r in rows)
    return "\n".join(f"{a:<{w}}  {v:<10}  {why}" + (f"\n{'':<{w}}  {'':<10}  missing: {m}" if m else "") for a, v, why, m in rows)


def main(root=ROOT):
    spec = tomllib.loads((Path(root) / "skills/kit/bigbang/vendors.toml").read_text())
    dirty, bad = git_state(root)
    rows = [("domain manifests", *manifests(root)), ("personalities (same for every exec)", *personas(root)),
            ("vendor context (cached docs/spec)", *vendors(spec)), ("quantum rail (cure to a hygienic rail)", *quantum(dirty=dirty, bad_subjects=bad)),
            ("facepalm learning", *facepalms(root))]
    print(render(rows))
    return 1 if any(r[1] == "broken" for r in rows) else 0


def codex_briefs(paths):
    from complaint_rate import rate
    from grantgate import codex_turns, repeated_ask

    sequences = [codex_turns(path) for path in paths]
    replies = [text for seq in sequences for role, text in seq if role == "agent"]
    return {
        "transcripts": len(paths),
        "final_replies": len(replies),
        "median_reply_words": median(len(reply.split()) for reply in replies) if replies else None,
        "replies_ending_in_tldr": sum(reply.splitlines()[-1].startswith("TLDR:") for reply in replies),
        "possible_reasks_in_last_reply": sum(bool(repeated_ask(seq)) for seq in sequences),
        "complaints": rate(paths),
    }


if __name__ == "__main__":
    if sys.argv[1:2] == ["--codex"]:
        if len(sys.argv) < 3:
            sys.exit("usage: performance.py --codex FILE...")
        print(json.dumps(codex_briefs(sys.argv[2:])))
        sys.exit(0)
    sys.exit(main())
