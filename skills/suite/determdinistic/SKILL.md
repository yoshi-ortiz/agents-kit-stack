---
name: determdinistic
description: Audit Markdown fields, normalize their structure, extract values and calculate totals, track ticket ids and their many-to-many links across Markdown documents, or design reciPYs prompts combining natural language, Python syntax and CSV.
---

# deterMDinistic

For reciPYs prompt design (Python gates, CSV rules, Mermaid flow), read [recipys](recipys.md) and follow it.

For Markdown operations, run `determdinistic.py` beside this skill using its absolute path.

- Audit: `python3 SCRIPT FILE.md` prints JSON values and line diagnostics.
- Fix: `python3 SCRIPT FILE.md --fix` prints normalized Markdown to stdout, pipe tables aligned.
  Review that output before replacing the source. Preserve ambiguous values and
  report any remaining diagnostics.
- Pretty: `python3 SCRIPT FILE.md --pretty` prints a human view with pipe tables and fenced `csv` blocks aligned in
  columns (`--tabs`: tab-separated) and fenced `mermaid` blocks drawn as box diagrams (`--ascii`: plain ASCII); a `.csv`
  file works too. It never rewrites the source: CSV padding is data, so the stored file stays compact. Diagrams need
  node and `npm install --prefix ~/.cache/determdinistic beautiful-mermaid@1.1.3`; without them the source stays.
- Cosmetic: `python3 SCRIPT cosmetic FILE` prints a `.csv` file, or a page's `csv` blocks, as `|` separated columns, and tabs
  when a table is wider than `--width` (160). `--write` aligns the columns inside a `.md` page's `csv` blocks, which stay `csv` blocks. It refuses `skills/`, `vendors/` and
  `learnings.md`, whose blocks code parses.
- Run: `python3 SCRIPT run FILE.md` runs each fence that ends its info string with `run` (```python run, ```bash run) and compares its stdout with the ```output fence after it. It exits 1 when an output is missing or stale, or a cell fails. Add `--write` to record the outputs. A cell runs alone, in the file's folder, with `TZ=UTC`, `LC_ALL=C` and a 20-second timeout. A fence that starts with `# Interpret as instructions; do not execute` never runs.
- For totals, ordered list counts, or table analytics, read `--help` or
  `query --help`.
- Tickets: `python3 SCRIPT tickets FILE.md... --pattern REGEX` indexes every
  ticket line (`- ENG-101 · req: R1, R2 · steps: …`, or a table row whose first
  cell holds the id) and emits each id it cites as a `links` edge. A line that
  only mentions an id is not a ticket. `--require status` reads `Status: live`
  from each ticket's text and reports a ticket without one. Any tracker convention works: repeat `--pattern` per
  convention (Linear `ENG-123`, `BUG-7`, `R1`). Add `--sql QUERY` to join tables
  `tickets`, `fields` and `links(src, field, dst)` in DuckDB: one ticket to many
  requirements, one requirement to many tickets. Bigbang's burndown reads
  the backlog through this mode.
- Context: `python3 context.py` beside this skill tests a project's leading words
  and its index tree from `AGENTS.md` (`[context]` in `guardrail.toml`).
  The project-root `determdinistic.py` runs three gates over it: `index`, `hygiene`, `prompts`.

Only `query` and `tickets --sql` require DuckDB; `tickets --sql` also runs on the
`duckdb` binary when the Python module is absent. Replace `SCRIPT` with the
script path and `FILE.md` with the target path.
