"""index: the context indexing convention. AGENTS.md is the one index every vendor reaches; it points, never holds.

- AGENTS.md carries a managed block between the markers below: one pointer per context file, with when to read it.
  bigbang owns only the text between the markers; the rest of AGENTS.md is the project's.
- A vendor whose host reads another memory file gets that file with an import of AGENTS.md (CLAUDE.md, GEMINI.md).
- Every pointer resolves, and every nested AGENTS.md (a directory's own index) is listed.
"""
import re
from pathlib import Path

from base import Fail, Module, git_out, read_rail, roadmap_file, runbooks_dir, template, write_new

START, END = "<!-- bigbang:index -->", "<!-- /bigbang:index -->"
FLOW = ("Flow: the `sketch` → `build` → `ship` → `check` skills, then repeat; `fix` for a pit stop, `kit` for setup. "
        "Every role runs the babysitter behavioral model the step skills link.")
BEHAVIOR_ENTRY = ("Behavior entry: before a campus shot, coaching or recovery, open the installed `babysit` skill "
                  "and read its `MODEL.md`. Then use the active host's shot route. If the skill cannot be resolved, "
                  "report the missing context rail before dispatch.")
INDEX = "AGENTS.md"
IMPORT = "@AGENTS.md"
MEMORY = {"claude-code": "CLAUDE.md", "antigravity": "GEMINI.md"}  # hosts that read a file other than AGENTS.md
POINTERS = [  # (path, when to read it); listed only when the path exists
    ("ROADMAP.md", "start every session here (`@ROADMAP.md`): tickets, order, status"),
    ("guardrail.toml", "project facts: domains, base branch, test command, ticket ids, limits"),
    ("HALLUCINATIONS.md", "before acting on a remembered fact"),
    ("sketch/BRIEF.md", "the approved brief and its prototype"),
    ("docs/specs/requirements.md", "the owner's words, verbatim (goals)"),
    ("docs/specs", "specs, one file per topic"),
    ("GLOSSARY.md", "the project's words; use them as written"),
    ("docs/specs/contracts.md", "the rails: each rule with the check that enforces it"),
    ("TANKS.md", "token spend verdicts per vendor"),
    ("receipts", "closing receipts per ticket: journey reports and screenshots"),  # homed to receipts.dir
]


def nested_indexes(root):
    listed = git_out(root, "ls-files", "-co", "--exclude-standard", "--", "*/AGENTS.md")
    return sorted(p for p in listed.splitlines() if p != INDEX and "/templates/" not in f"/{p}")  # a template is no index


def homed(path, rail):
    """A default pointer moved to the project's own homes (`runbooks`, `spec` in guardrail.toml)."""
    spec = rail.get("spec") if isinstance(rail.get("spec"), str) else "docs/specs"
    receipts = rail.get("receipts") if isinstance(rail.get("receipts"), dict) else {}
    for default, home in (("runbooks", runbooks_dir(rail)), ("docs/specs", spec), ("ROADMAP.md", roadmap_file(rail)), ("receipts", receipts.get("dir", "receipts"))):
        if path == default or path.startswith(default + "/"):
            return home + path[len(default):]
    return path


def entries(root):
    root = Path(root)
    rail = read_rail(root)
    homes = [(homed(p, rail), w) for p, w in POINTERS]
    found = [(p, when.replace("ROADMAP.md", p) if p != "ROADMAP.md" and when.startswith("start every session") else when)
             for p, when in homes if (root / p).exists()]
    found += [(p, "that directory's own index") for p in nested_indexes(root)]
    return found


def block(root):
    lines = [START, "## Index", "", "Read a file when its line applies; nothing here needs reading up front.", "",
             FLOW, ""]
    compass = read_rail(root).get("compass")
    if isinstance(compass, list) and "babysitter" in compass:
        lines += [BEHAVIOR_ENTRY, ""]
    lines += [f"- [{p}]({p}) — {when}" for p, when in entries(root)]
    return "\n".join(lines + [END])


def current_block(text):
    m = re.search(re.escape(START) + r".*?" + re.escape(END), text, re.S)
    return m.group(0) if m else None


def with_block(text, new):
    old = current_block(text)
    if old is not None:
        return text.replace(old, new)
    return text + ("" if text.endswith("\n") or not text else "\n") + ("\n" if text else "") + new + "\n"


def imports_index(path):
    path = Path(path)
    if path.is_symlink():
        return path.resolve().name == INDEX
    return path.is_file() and any(line.strip() == IMPORT for line in path.read_text().splitlines())


def claude_rule_targets(root):
    """[(relpath, @import line)] for Claude Code's native `.claude/rules/*.md` auto-loading convention."""
    root = Path(root)
    rail = read_rail(root)
    targets = []
    compass = rail.get("compass") if isinstance(rail.get("compass"), list) else []
    if "babysitter" in compass:
        local = "skills/suite/babysitting/babysitter.md"
        targets.append((".claude/rules/babysitter.md", f"@{local}" if (root / local).is_file() else "@~/.claude/skills/suite/babysitting/babysitter.md"))
    learnings = homed("docs/specs/learnings.md", rail)
    if (root / learnings).is_file():
        targets.append((".claude/rules/learnings.md", f"@{learnings}"))
    return targets


def imports_line(path, line):
    path = Path(path)
    return path.is_file() and any(l.strip() == line for l in path.read_text().splitlines())


def broken_imports(root, path):
    """Return @-import targets in a memory file (CLAUDE.md, GEMINI.md) that do not resolve to an existing file."""
    path = Path(path)
    if not path.is_file() or path.is_symlink():
        return []
    bad = []
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line.startswith("@") or len(line) < 2 or " " in line:
            continue
        target = line[1:]
        resolved = Path(target).expanduser() if target.startswith(("~", "/")) else Path(root) / target
        if not resolved.exists():
            bad.append(target)
    return bad


class Index(Module):
    name = "index"

    def probe(self, ctx):
        root, fails = ctx.root, []
        path = root / INDEX
        if not path.is_file():
            return [Fail(f"{INDEX} missing", "bigbang (writes the index)")]
        text = path.read_text()
        if current_block(text) != block(root):
            fails.append(Fail(f"{INDEX} index block missing or stale", "bigbang (rewrites only the block between its markers)"))
        for target in re.findall(r"\]\(([^)#\s]+)\)", current_block(text) or ""):
            if not (root / target).exists():
                fails.append(Fail(f"{INDEX} points at {target}, which does not exist", "bigbang (rebuilds the block)"))
        for agent, name in MEMORY.items():
            if agent not in ctx.pack.agents:
                continue
            memory = root / name
            if memory.exists() and not imports_index(memory):
                fails.append(Fail(f"{name} does not import {INDEX}; {agent} would miss the index",
                                  f"add a line `{IMPORT}` to {name} (or make it a symlink to {INDEX})"))
            elif not memory.exists():
                fails.append(Fail(f"{name} missing; {agent} reads it instead of {INDEX}", f"bigbang (writes `{IMPORT}`)"))
            for missing in broken_imports(root, memory):
                fails.append(Fail(f"{name} imports missing path `@{missing}`",
                                  f"fix or remove `@{missing}` in {name}", manual=True))
        if "claude-code" in ctx.pack.agents:
            for rel, line in claude_rule_targets(root):
                rule = root / rel
                if not imports_line(rule, line):
                    fails.append(Fail(f"{rel} missing `{line}`; Claude Code skips Markdown links without @-import or .claude/rules",
                                      f"bigbang (writes `{line}` in {rel})"))
        return fails

    def apply(self, ctx):
        root, actions = ctx.root, []
        path = root / INDEX
        if not path.is_file():
            actions.append((f"write {INDEX} with the index", lambda: write_new(path, template("AGENTS.md") + "\n" + block(root) + "\n")))
        elif current_block(path.read_text()) != block(root):
            actions.append((f"refresh the index block in {INDEX}", lambda: path.write_text(with_block(path.read_text(), block(root)))))
        for agent, name in MEMORY.items():
            memory = root / name
            if agent not in ctx.pack.agents:
                continue
            if not memory.exists():
                actions.append((f"write {name} importing {INDEX}", lambda name=name: write_new(root / name, IMPORT + "\n")))
            elif not memory.is_symlink() and not imports_index(memory):
                actions.append((f"import {INDEX} at the top of {name}",
                                lambda memory=memory: memory.write_text(IMPORT + "\n\n" + memory.read_text())))
        if "claude-code" in ctx.pack.agents:
            for rel, line in claude_rule_targets(root):
                rule = root / rel
                if not rule.exists():
                    actions.append((f"write {rel} importing {line}", lambda rule=rule, line=line: write_new(rule, line + "\n")))
                elif not imports_line(rule, line):
                    actions.append((f"import {line} at the top of {rel}",
                                    lambda rule=rule, line=line: rule.write_text(line + "\n\n" + rule.read_text())))
        return actions

    def report(self, ctx):
        found = entries(ctx.root)
        return [f"index: {INDEX} points at {len(found)} file(s); "
                + ", ".join(f"{name} → {INDEX}" for a, name in MEMORY.items() if a in ctx.pack.agents)]
