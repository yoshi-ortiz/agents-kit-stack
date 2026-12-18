"""manifest_run: run each domain manifest's `scaffold.check` on a real directory and say whether it tells a good repo from a bad one.

  python3 manifest_run.py        one line per domain: empty / scaffolded / conforming result, and a verdict (exit 1 when a manifest misbehaves)
A check that cannot fail proves nothing, so each domain is run three ways where it applies: an empty directory, the scaffold's own files, and a
conforming fixture. A manifest whose steps need the network (npx, npm) is reported `not run`, never passed. Stdlib, no model.
"""
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills/kit/bigbang"))
import scaffold  # noqa: E402

# what a conforming repo of each craft holds, beyond the scaffold's own files: only what its check reads
CONFORMING = {
    "cad": {"Makefile": "all:\n\t@true\n"},
    "technical-printing": {"pyproject.toml": "[project]\nname = 'printer'\n"},
    "embodied-agents": {"pyproject.toml": "[project]\nname = 'embodied'\n"},
    "sketch": {"sketch/BRIEF.md": "# Brief\n\n- **Goal:** a page the owner can open\n- **For:** the owner\n- **Owner words:** make it plain\n- **Constraints:** none\n- **Domain:** web\n"},
    "sysadmin": {"Taskfile.yml": "version: '3'\ntasks:\n  hello:\n    desc: say hi\n    cmds:\n      - echo hi\n"},
}


def manifest(domain, root=ROOT):
    return tomllib.loads((Path(root) / f"skills/kit/domains/{domain}.toml").read_text())


def execute(check, folder):
    line = check.replace("{determdinistic}", str(scaffold.DETERMDINISTIC))
    done = subprocess.run(["sh", "-c", line], cwd=folder, capture_output=True, text=True, timeout=120)
    return "pass" if done.returncode == 0 else "fail"


def scaffold_into(folder, spec, root=ROOT):
    for target, source in (spec.get("files") or {}).items():
        dest = Path(folder) / target
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(Path(root) / "skills/kit/domains/files" / source, dest)


def run(domain, root=ROOT):
    spec = manifest(domain, root).get("scaffold") or {}
    check, out = spec.get("check", ""), {"domain": domain}
    with tempfile.TemporaryDirectory() as d:
        out["empty"] = execute(check, d)
    if spec.get("steps"):
        out["scaffolded"], out["why"] = "not run", "its steps (npx, npm install) need the network"
    else:
        with tempfile.TemporaryDirectory() as d:
            scaffold_into(d, spec, root)
            out["scaffolded"] = execute(check, d) if spec.get("files") else "n/a"
    if domain in CONFORMING:
        with tempfile.TemporaryDirectory() as d:
            scaffold_into(d, spec, root)
            for name, text in CONFORMING[domain].items():
                p = Path(d) / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text)
            out["conforming"] = execute(check, d)
    return out


def verdict(results):
    """proven: every domain ran and behaved. broken: one ran and misbehaved. unproven: one could not run here."""
    if any(r["ran"] and not r["ok"] for r in results.values()):
        return "broken", "a manifest check misbehaved: " + ", ".join(d for d, r in results.items() if r["ran"] and not r["ok"])
    if any(not r["ran"] for r in results.values()):
        return "unproven", "not run here: " + ", ".join(d for d, r in results.items() if not r["ran"])
    return "proven", f"{len(results)} manifest checks ran and behaved"


EXPECT = {  # what a sound check does in each state; None means the state is not expected to be run
    "cad": {"empty": "fail", "conforming": "pass"},
    "technical-printing": {"empty": "fail", "conforming": "pass"},
    "embodied-agents": {"empty": "fail", "conforming": "pass"},
    "sketch": {"empty": "fail", "scaffolded": "fail", "conforming": "pass"},  # stops on purpose until the brief is filled
    "book": {"scaffolded": "pass"},
    "sysadmin": {"empty": "fail", "conforming": "pass"},  # needs the task and tailscale CLIs on this machine
    "darwin": {"empty": "pass"},  # a host check: it passes where it runs on Apple silicon with a container runtime (this Mac)
    "astro": {},
}


def judge(results):
    out = {}
    for d, r in results.items():
        want = EXPECT.get(d, {})
        bad = {k: (r.get(k), v) for k, v in want.items() if r.get(k) != v}
        out[d] = {"ok": not bad, "ran": r.get("scaffolded") != "not run", "detail": bad}
    return out


def main():
    names = sorted(p.stem for p in (ROOT / "skills/kit/domains").glob("*.toml"))
    results = {n: run(n) for n in names}
    for n, r in results.items():
        print(f"{n:9} empty={r.get('empty'):5} scaffolded={r.get('scaffolded'):8} conforming={r.get('conforming', '-'):5} {r.get('why', '')}")
    v, why = verdict(judge(results))
    print("verdict:", v, "-", why)
    return 1 if v == "broken" else 0


if __name__ == "__main__":
    sys.exit(main())
