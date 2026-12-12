"""shot_eval: score one Claude shot from its transcript, so a method change is kept only when the number climbs.

  python3 shot_eval.py ROLE FILE.jsonl [--record LEDGER]   ROLE: ceo, cto, swe or lab. Prints the row; with --record appends it and says up or not.
Reward, compared in order: commits with a passing peer review per commit, role skills loaded of those the role must load
(vendors.toml `load`), then fewer owner complaints per 100 owner turns, then fewer input tokens per commit. Stdlib, no model.
"""
import json
import re
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import complaint_rate  # noqa: E402

VENDORS = Path(__file__).resolve().parents[2] / "kit/bigbang/vendors.toml"


def must_load(role):
    try:
        return tomllib.loads(VENDORS.read_text()).get("roles", {}).get(role, {}).get("load", [])
    except (OSError, ValueError):
        return []


def measure(path):
    m = {"skills": [], "subagents": 0, "nested": 0, "commits": 0, "reviews": 0, "owner": 0, "complaints": 0, "tokens": 0, "peak": 0}
    seen = set()
    for line in Path(path).read_text(errors="ignore").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get("isSidechain"):
            continue
        msg = row.get("message") or {}
        c = msg.get("content")
        if row.get("type") == "user" and not row.get("isMeta"):
            t = c if isinstance(c, str) else "\n".join(x.get("text", "") for x in c or [] if isinstance(x, dict) and x.get("type") == "text")
            m["skills"] += re.findall(r"<command-name>/([^<]+)</command-name>", t)
            t = t.strip()
            if t and not t.startswith(("<", "[Request", "Caveat:")) and "<cross-session-message" not in t and len(t) <= complaint_rate.MAX:
                m["owner"] += 1
                m["complaints"] += bool(complaint_rate.complaint(t))
        elif row.get("type") == "assistant":
            u = msg.get("usage") or {}
            if msg.get("id") not in seen:  # one call is written as several rows
                seen.add(msg.get("id"))
                n = sum(u.get(k, 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
                m["tokens"] += n
                m["peak"] = max(m["peak"], n)
            for b in c if isinstance(c, list) else []:
                if b.get("type") != "tool_use":
                    continue
                name, inp = b.get("name", ""), b.get("input") or {}
                cmd = str(inp.get("command", ""))
                if name == "Skill":
                    m["skills"].append(str(inp.get("skill", "")))
                m["subagents"] += name == "Agent"
                m["nested"] += name.endswith("start_session")
                m["commits"] += bool(re.search(r"\bgit\b[^\n;&|]*\bcommit\b", cmd))
                m["reviews"] += len(re.findall(r"peerqa\.py\W+record|\$Q record", cmd))
    return m


def score(role, m):
    need = must_load(role)
    loaded = [s for s in need if any(s.split(":")[-1] in used for used in m["skills"])]
    reward = [round(min(m["reviews"] / max(m["commits"], 1), 1), 2), round(len(loaded) / len(need), 2) if need else 1.0,
              -round(100 * m["complaints"] / max(m["owner"], 1), 1), -(m["tokens"] // max(m["commits"], 1))]
    return {"role": role, "reward": reward, "missing_skills": [s for s in need if s not in loaded], **m, "skills": len(m["skills"])}


def climbed(row, ledger):
    """True when the row beats the last recorded row of its role; None when there is no baseline."""
    try:
        past = [r for line in Path(ledger).read_text().splitlines() if (r := json.loads(line))["role"] == row["role"]]
    except OSError:
        past = []
    return row["reward"] > past[-1]["reward"] if past else None


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    row = {"file": Path(argv[1]).stem[:8], **score(argv[0], measure(argv[1]))}
    print(json.dumps(row))
    if "--record" in argv:
        ledger = Path(argv[argv.index("--record") + 1])
        up = climbed(row, ledger)
        ledger.parent.mkdir(parents=True, exist_ok=True)
        with ledger.open("a") as f:
            f.write(json.dumps(row) + "\n")
        print("baseline" if up is None else "kept: the reward climbed" if up else "revert: the reward did not climb")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
