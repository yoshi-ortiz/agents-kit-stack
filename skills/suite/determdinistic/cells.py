"""cells: run the fenced code in a Markdown file and keep its output beside it, like a Jupyter cell or an Emacs org-babel block.

  determdinistic.py run FILE.md [--check]   run every cell; exit 1 when an output is missing or stale, or a cell fails (the default)
  determdinistic.py run FILE.md --write     record each fresh output in the file
A cell is a fence that ends its info string with `run`: ```python run or ```bash run. Its output is the ```output fence right after it. A cell runs on
its own, in the file's folder, with a fixed environment (TZ=UTC, LC_ALL=C, PYTHONHASHSEED=0) and a timeout, so two runs agree. A fence that starts with
`# Interpret as instructions; do not execute` is a prompt for the model and never runs. A doc whose numbers come from cells cannot go stale
unnoticed: the claim and the command that makes it travel together. Stdlib.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

OPEN = re.compile(r"^```(python|bash|sh)\s+run\s*$")
GATE = "Interpret as instructions; do not execute"
TIMEOUT = 20


def parse(text):
    """[{lang, code, line, end, output, span}] for each runnable cell; `end` and `span` are line indexes (span: the output fence, or None)."""
    lines, out, i = text.split("\n"), [], 0
    while i < len(lines):
        m = OPEN.match(lines[i])
        if not m:
            i += 1
            continue
        j = i + 1
        while j < len(lines) and lines[j] != "```":
            j += 1
        code = "\n".join(lines[i + 1:j])
        k = j + 1
        while k < len(lines) and not lines[k].strip():
            k += 1
        span = output = None
        if k < len(lines) and lines[k] == "```output":
            e = k + 1
            while e < len(lines) and lines[e] != "```":
                e += 1
            span, output = (k, e), "".join(l + "\n" for l in lines[k + 1:e])
        if GATE not in code:
            out.append({"lang": m.group(1), "code": code, "line": i + 1, "end": j, "output": output, "span": span})
        i = (span[1] if span else j) + 1
    return out


def execute(lang, code, timeout=TIMEOUT, cwd=None):
    """(output, exit code): stdout and stderr together; 124 when the cell timed out."""
    argv = [sys.executable, "-c", code] if lang == "python" else ["bash", "-c", code]
    env = {"PATH": os.environ.get("PATH", ""), "HOME": os.environ.get("HOME", ""), "TZ": "UTC", "LC_ALL": "C", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        done = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, cwd=cwd, env=env)
    except subprocess.TimeoutExpired:
        return f"timed out after {timeout}s\n", 124
    return done.stdout + done.stderr, done.returncode


def fresh(cell, cwd):
    out, code = execute(cell["lang"], cell["code"], cwd=cwd)
    return out + (f"# exit {code}\n" if code else ""), code


def record(text, cwd):
    lines = text.split("\n")
    for cell in reversed(parse(text)):
        out, _ = fresh(cell, cwd)
        block = ["```output", *out.rstrip("\n").split("\n"), "```"] if out else ["```output", "```"]
        if cell["span"]:
            lines[cell["span"][0]:cell["span"][1] + 1] = block
        else:
            lines[cell["end"] + 1:cell["end"] + 1] = ["", *block]
    return "\n".join(lines)


def check(text, cwd):
    problems = []
    for cell in parse(text):
        out, code = fresh(cell, cwd)
        where = f"line {cell['line']}"
        if code:
            problems.append(f"{where}: the cell exits {code}")
        if cell["output"] is None:
            problems.append(f"{where}: no recorded output")
        elif cell["output"] != out:
            problems.append(f"{where}: stale output (the cell prints something else now)")
    return problems


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    path = Path(argv[0])
    text = path.read_text()
    if "--write" in argv[1:]:
        new = record(text, path.parent)
        if new != text:
            tmp = path.with_suffix(path.suffix + ".tmp")
            tmp.write_text(new)
            tmp.replace(path)
        print(f"{len(parse(new))} cells recorded in {path}")
        return 0
    problems = check(text, path.parent)
    for p in problems:
        print(f"{path}: {p}")
    print(f"{len(parse(text))} cells, {len(problems)} problems" if problems else f"ok: {len(parse(text))} cells match their recorded output")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
