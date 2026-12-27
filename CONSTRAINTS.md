# Constraints

**YSTACK is ADK software first:** code that agent sessions load and that refuses a repeated mistake before it happens. It is not a
document library, a campus app, or a copy of a vendor's framework. When code and prose compete, the code ships and the prose is cut.

Last reviewed: 2026-12-22. One command gives the verdict: `python3 check.py && python3 replay.py`.
A session that runs with the kit cannot commit here while either one fails.

## Floor

- A change to `adk/` comes with the real turn it fixes; a rule without its case is refused.
- Notes in `knowledge/` and `vendors(draft)/` are reference. The software never reads them, and a session opens one only for the ticket at hand.
- `methods.py` may carry the steps of BMAD, GSD and EGM in its own words; his yes, 2026-12-24.
- No stub, no skipped check, no silenced checker, no private chat or secret in the repo.
- A limit here is not loosened to make a change pass. Loosening one is its own commit, with the reason, after the owner's yes.

## Enforced

| Limit | Rule | Why this number | Checked by |
| --- | --- | --- | --- |
| Root | only the names in `ROOT` of `check.py` | a new folder or document at the root is how a kit turns into a library | `check.py` |
| Independence | no code file names `knowledge` or `vendors(draft)` | deleting every note must leave the software working | `check.py` |
| Dependencies | 0 outside the Python standard library | the hook runs before every tool call, on any machine | `check.py` |
| Start text | ≤ 150 words | every session pays for it; it was 142 on 2026-12-22 | `check.py` |
| Root prose | ≤ 3200 words | what an agent may have to read before it builds | `check.py` |
| Secrets | 0 findings | outside opinion, not our own test | `gitleaks`, run by `check.py` |
| His corrections | every case refused by its own rule | the reason the kit exists | `replay.py` |

## Measured, not enforced

| Metric | 2026-12-22 | Direction |
| --- | --- | --- |
| Hook time on a 27 MB chat | 0.16 s | must not grow |
| Code in `adk/` | 2200 lines on 2026-12-24 | delete before adding |

## Exceptions

None. An exception needs an owner and a date.
