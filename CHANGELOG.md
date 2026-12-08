# Changelog

Curated changes grouped by impact. Versions follow monotonic Semantic Versioning (`vMAJOR.MINOR.PATCH`) and explicit baseline channel tags (`dev.<channel>`).

## [Unreleased]

### Deprecated
- Prose gates: `python` fences marked `# Interpret as instructions; do not execute` (16 fences in 14 files). Advisory until the first fence migrates. Replacement: an observable audit, spec in [context/observable-audits.md](context/observable-audits.md). Planned for v0.0.8.

### Added
- Vendor model sources and distribution changes can use the `[dev.vendor]` commit and tag channel.

## [dev.behavioral] - 2026-12-03

### Added
- Five-pillar Dementia Gate specification ([context/dementia-gate.md](context/dementia-gate.md)) and deterministic CLI (`skills/fix/scripts/dementia_gate.py`) covering per-harness context, `85`/`89`/`95` tank levels, 15-minute CEO briefs, non-bubbling campus autonomy, `board:` and `summon:` topic allowlists, and the persona-versus-proof boundary.
- Automatic single-pass session pushback logging in `pits.py` (`watch.audit_rows`) writing atomically (`O_APPEND`) to `.bigbang/pushback.jsonl` and escalating cross-session repeats to `breach`.
- Canonical pushback learnings ledger ([context/learnings.md](context/learnings.md)) and Claude Code `.claude/rules/` auto-import projection in `bigbang` (`index.py`).
- Agentic versioning slop gate (`skills/fix/scripts/versiongate.py`) with `pre-commit` and `commit-msg` hooks enforcing branch naming (`main`, `dev`, `slop`), domain commit suffixes (`[dev.docs]`, `[dev.skill]`, `[dev.runbook]`, `[dev.performance]`) matched against staged paths, monotonic semver tags, and worktree hygiene.
- Check-only `darwin` and `sysadmin` domain manifests ported from `feat/darwin-sysadmin-domains`.

### Changed
- Upgraded `tankgate.py` alert ladder from `80,88` to `85,89,95` (`alert`, `careful`, `critical`) and replaced truncating writes with per-thread `os.replace` atomic writes.
- Rewrote [SPEC.md](SPEC.md) (`V2`) to Spec-Driven Development and Global English technical-writing standards with zero open questions, and set trunk `base = "main"` in `guardrail.toml`.
- Archived prior `dev`, `lab-v2`, `main`, remote branches, and all worktree branches into `slop`.

### Fixed
- Stripped code spans and quoted phrases before `PATRONIZING` matching in `watch.py` and wired `railgate.py brief` to block patronizing briefs at `wrap_up`.
