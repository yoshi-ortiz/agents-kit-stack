---
name: kit
description: Load any skill from the Kit catalog on demand without preloading it, configure a domain's MCP servers, or add a catalog source. Use when the user names a catalog skill in prose, when a /publisher:skill command arrives as plain text, or for kit, kit <skill>, kit <domain>, kit add, kit-starter-pack.
---

# Kit

The setup persona: Cyber Yoshi outside the loop, giving every agent in [PACK.md](PACK.md) the harness core
(the four flow steps, `kit`, `fix`, `determdinistic`) and on-demand catalog access. Each step's own `PACK.md`
names what that step loads.

`K` means `python3 packages.py` using the script beside this skill. Run it from the user's project for project commands.

| The user says | Run | Then |
| --- | --- | --- |
| `kit` | `K` | Report the `ok` or `FAIL` lines. On `first run`, run `K kit-starter-pack`. |
| `kit-starter-pack` | `K kit-starter-pack` | Report the last line. |
| `kit <skill>` or `kit <publisher>:<skill>` | `K use <skill>` with the supplied name | Follow the printed skill (or report matching skills if it is a tag). Resolve relative paths from the printed `dir`. |
| `kit tag [<tag>...]` or `kit <tag>` | `K tag <tag>...` | Report the matching skills and domains (or list all tags when none given). |
| `kit domain <domain>`, or a declared domain such as `kit cloud` | `K domain <domain>` | Report the project MCP servers and available skill commands. |
| `kit add <github url or owner/repo>` | `K add <url>` | Then run `K kit-starter-pack`. |
| `kit install <skill>` | `K <skill>` | Install in the project for native discovery. |
| `kit remove <skill>` | `K remove <skill>` | |
| `kit tools` | `K tools` | |
| `kit pack [<step>]` | `K pack <step>` | Report each on-demand load of that flow step and where it resolves. |
| `bigbang [args]`, `kit bigbang` | `K bigbang <args>` | Follow the Bigbang section below. |

Rules:

0. A skill name in the user's words (`ponytail skill`, `use stageshow`) or a `/publisher:skill` that arrived as plain text means `K use <name>`, then follow it. Catalog skills are explicit-only, so this is how an agent loads them on demand.
1. `use` says a name is offered twice: run `K use owner/repo:<skill>` with the source the user means.
2. After setup, Claude Code has `/publisher:skill`, Codex has `$publisher:skill`, Cursor and Zed have `/publisher-skill`, and Pi has `/skill:publisher-skill`. In Antigravity, use `/kit publisher:skill`.
3. Read [PACK.md](PACK.md) when editing the catalog. Put skill repositories under `# Batteries included` and MCP endpoints under `# MCP servers`. A domain activates only the servers it lists as `mcp:name`.
4. For a release check, run `K verify --strict-context` (`--strict-projection` remains an alias). It probes fresh Claude and Codex startup context: every core skill must appear and no catalog skill may appear. Plugin inventory token estimates do not measure loaded context.

## Bigbang

`K bigbang` is the setup CLI every checkout runs first (`skills/kit/bigbang`, spec in
[bigbang/SPEC.md](bigbang/SPEC.md)). Each module prints `ok`, `done:` or `FAIL: … · fix: …`; apply each fix and
run it again until it exits 0. A `FAIL` no fix clears goes to the owner as its exact line.

- **New checkout.** No `guardrail.toml`: `K bigbang <domain>` with a `PACK.md # Domains` entry, or
  `K bigbang core`; no stack yet: `K bigbang sketch` and the `sketch` step.
- **Parachute (derailed campus).** When both code and context are broken (`spec/v1.draft.md` `PARA-1..5`, precedent `gear/loklik/parachute/`): freeze the legacy repo without deleting history, extract verified invariants (`CONSTRAINTS.md`, `FACEPALMS.memo.md`, `wins.memo.md`, recoverable modules) into `parachute/`, keep **stack manifests** separate from **agent manifests**, then run `K bigbang <domain> --dry-run` before writing anything.
- **Stack vs agent manifests.** `guardrail.py` reports both separately (`stack`: `package.json`, `pyproject.toml`, `Cargo.toml`, etc., up to depth 3; `agent`: `guardrail.toml`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.claude/settings.json`, `.claude/rules/babysitter.md`, `.agents/hooks.json`). `index.py` fails dangling `@`-imports in `CLAUDE.md`/`GEMINI.md`. `guardrail.py` fails stale `.bigbang/hooks` or missing absolute `core.hooksPath`.
- **Chaos.** Every file needs one home and every module depth: map each top-level path to its home, then turn
  the map into tickets for the `sketch` step to frontier and the `build` step to burn.
- **Flags.** `[domain...] [--compass goals,babysitter,tanks] [--dry-run] [--paid] [--sync] [--only <module>]`.
  `--dry-run` still prints unfixable (`manual`) `FAIL` lines and `report()` summaries. `--paid` spends money: run it on the owner's yes.
- **After `bigbang <domain>`.** Set `## Goal` in `ROADMAP.md` and `test` in `guardrail.toml` (when stack manifests are nested, `guardrail` names them explicitly). Verify with `python3 skills/fix/scripts/coach.py <campus>` (exit 0) and `python3 skills/fix/scripts/pits.py --no-record <transcript.jsonl>` for cross-campus audits (Antigravity `brain/<uuid>/.system_generated/logs/transcript.jsonl` resolves to `<uuid>`).
- **Owner-owned.** `guardrail.toml`, `HALLUCINATIONS.md`, the backlog and the owner's words change in a commit
  with `Owner-Approved: <owner>` and those words in the body.
