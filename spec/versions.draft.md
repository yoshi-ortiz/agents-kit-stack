# Version names (draft)

Status: draft. Read from git tags, the specs, and `TODO.md` on 2026-12-16.

| Version | What it was |
| --- | --- |
| `archive/v0.8.0`, `archive/v1.0.0` to `archive/v1.2.0` | Old release tags, archived |
| `v0.0.2`, `v0.0.3`, `v0.0.4` | The owner's patch numbering; `v0.0.4` is the latest tag outside the archive |
| `v0.0.5` | Quantum jump cure spec, not tagged |
| `v0.0.8` | Observable audits, not tagged |
| `V2`, `V3` | Never releases: an agent invented them (owner, 2026-12-16) |
| `0preview`, `V1` | Interoperable context delta |
| `v1.0a` | Name of [the current spec draft](v1.draft.md) |

## Decision (owner, 2026-12-16)

- Work is on the `v0.9` line, tagged `v0.9.<patch>`.
- v1.0a is the goal: a user quality pass, then promotion by the president.

`versiongate.py` accepts `v0.9.0`. It rejects `v1.0a` as a tag, so the promotion tag is open: `v1.0.0` repeats an archived number.
