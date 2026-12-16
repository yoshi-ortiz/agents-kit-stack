"""PSEUDOgate: the gate dialect of reciPYs. A gate fence is checked, then compiled into a hook, so a gate cannot stay prose.

  python3 pseudogate.py lint [FILE...]        every gate fence has a trigger, an exit and a named hand-off (default: the runbooks); exit 1 when any fails
  python3 pseudogate.py compile FENCE_FILE    print the hook script for one fence in the dialect
  python3 pseudogate.py run FENCE_FILE        Stop hook: reads the event on stdin, prints {"decision":"block",...} when the gate says stop
A gate fence is a ```python block that starts with `# Interpret as instructions; do not execute.` Its method needs a `Trigger:` line. The fence
needs an exit (`stop(`, `proceed(`, `ask(`, return) and a named hand-off (`hand_to("x")`, or a `stop`/`ask` call whose message names the act).
The dialect the compiler accepts is small on purpose: assignments from known checks, `if <checks>: stop("...")`, and `proceed()`. A fence outside it is
refused, never guessed. Stdlib, no model.
"""
import ast
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grantgate  # noqa: E402
import versiongate  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
MARK = "Interpret as instructions; do not execute"
FENCE = re.compile(r"```python\n(.*?)```", re.S)
TRIGGER = re.compile(r"(?m)^\W*Trigger\W*:?\W*\S")
EXIT = re.compile(r"\b(stop|proceed|ask)\s*\(|\breturn\b|\braise\b")
HAND = re.compile(r"""hand_to\(\s*["'][^"']+["']|\b(stop|ask)\(\s*["'][^"']{3,}["']""")


class Refused(Exception):
    pass


def methods(text):
    """[(heading, body)] split at each `## ` heading outside a fence."""
    out, head, buf, fence = [], "", [], False
    for line in text.splitlines():
        if line.startswith("```"):
            fence = not fence
        if line.startswith("## ") and not fence:
            out.append((head, "\n".join(buf)))
            head, buf = line[3:].strip(), []
        else:
            buf.append(line)
    out.append((head, "\n".join(buf)))
    return out


def check(text):
    """[(method, [problem])] one entry per gate fence: the parts it lacks (an empty list is a gate that passes)."""
    out = []
    for head, body in methods(text):
        for fence in FENCE.findall(body):
            if MARK not in fence:
                continue
            before = body.split("```python", 1)[0]
            code = "\n".join(l for l in fence.splitlines() if not l.lstrip().startswith("#"))
            lacks = []
            if not TRIGGER.search(before):
                lacks.append("no trigger line before the gate")
            if not EXIT.search(code):
                lacks.append("no exit (stop, proceed, ask or return)")
            if not HAND.search(code):
                lacks.append("no named hand-off (hand_to(\"x\") or a stop or ask message that names the act)")
            out.append((head or "file", lacks))
    return out


def lint(text):
    """[problem] for each gate fence that lacks a trigger, an exit or a named hand-off."""
    return [f"{head}: {p}" for head, lacks in check(text) for p in lacks]


def report(files):
    total = passing = 0
    failing = []
    for f in files:
        for head, lacks in check(Path(f).read_text()):
            total += 1
            passing += not lacks
            failing += [(str(f), f"{head}: {p}") for p in lacks]
    return {"gates": total, "passing": passing, "failing": failing}


# the checks a fence may call, as grantgate reads them: name -> (callable over (turns, **kw))
def _owner_grant(turns, window=6):
    owners = [t for r, t in turns if r == "owner"][-window:]
    return next((t for t in reversed(owners) if grantgate.is_grant(t)), None)


def _reply_reasks(turns):
    if not turns or turns[-1][0] != "agent":
        return False
    return bool(grantgate.REASK.search(grantgate.SKIP.sub(" ", turns[-1][1]).strip()[-350:]))


CHECKS = {"owner_grant": _owner_grant, "reply_reasks": _reply_reasks}


def compile_fence(text):
    """The gate as a function of a transcript path: the stop message, or '' to proceed. Refuses anything outside the dialect."""
    m = FENCE.search(text) if "```" in text else None
    code = m.group(1) if m else text
    tree = ast.parse(code)
    steps = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.value, ast.Call):
            call = node.value
            if not isinstance(call.func, ast.Name) or call.func.id not in CHECKS:
                raise Refused(f"unknown check {ast.unparse(call.func)}")
            steps.append(("set", node.targets[0].id, call.func.id, {k.arg: ast.literal_eval(k.value) for k in call.keywords}))
        elif isinstance(node, ast.If) and len(node.body) == 1 and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Call) and getattr(node.body[0].value.func, "id", "") == "stop":
            steps.append(("if", node.test, ast.literal_eval(node.body[0].value.args[0])))
        elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and getattr(node.value.func, "id", "") == "proceed":
            steps.append(("proceed",))
        elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            continue
        else:
            raise Refused(f"outside the dialect: {ast.unparse(node)[:60]}")
    names = {s[1] for s in steps if s[0] == "set"}
    for s in steps:
        if s[0] == "if":
            for n in ast.walk(s[1]):
                if isinstance(n, ast.Name) and n.id not in names and n.id not in CHECKS:
                    raise Refused(f"unknown name {n.id}")
                if isinstance(n, ast.Call) and getattr(n.func, "id", "") not in CHECKS:
                    raise Refused(f"unknown check {ast.unparse(n.func)}")

    def gate(path):
        turns = grantgate.turns(path)
        env = {}
        for s in steps:
            if s[0] == "set":
                env[s[1]] = CHECKS[s[2]](turns, **s[3])
            elif s[0] == "if":
                scope = {**env, **{k: (lambda *a, _f=v: _f(turns, *a)) for k, v in CHECKS.items()}}
                if eval(compile(ast.Expression(s[1]), "<gate>", "eval"), {"__builtins__": {}}, scope):  # noqa: S307 (the tree was checked above)
                    return s[2].format(**{k: (v or "") for k, v in env.items()})
        return ""
    return gate


def hook_output(gate, event):
    if event.get("stop_hook_active"):
        return ""
    why = gate(event.get("transcript_path", ""))
    return json.dumps({"decision": "block", "reason": why}) if why else ""


def runbook_files():
    return sorted(p for g in versiongate.RUNBOOKS for p in ROOT.glob(g))


def main(argv):
    if argv[:1] == ["lint"]:
        files = [Path(a) for a in argv[1:]] or runbook_files()
        r = report(files)
        for f, p in r["failing"]:
            print(f"FAIL {Path(f).name}: {p}")
        print(f"{r['passing']} of {r['gates']} gate fences have a trigger, an exit and a named hand-off")
        return 1 if r["failing"] else 0
    if argv[:1] == ["compile"] and len(argv) == 2:
        compile_fence(Path(argv[1]).read_text())
        print(f"ok: {argv[1]} is inside the dialect")
        return 0
    if argv[:1] == ["run"] and len(argv) == 2:
        out = hook_output(compile_fence(Path(argv[1]).read_text()), json.load(sys.stdin))
        if out:
            print(out)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
