# Spec: Anthropic vendor (Claude Code, desktop app and CLI) — V1

Status: written from measured sessions on 2026-12-08. The decisions below marked *open* wait for the owner; nothing here is enforced by prose alone.

## What was measured

The last three `loklik-icraft` sessions in the Claude desktop app, read from their transcripts with `pits.py` and `watch.py` (read-only):

| Session | Assistant turns with refusal wording | Share of output tokens in them | Input tokens |
| --- | --- | --- | --- |
| `4e4ff0c3` | 20 of 97 | 2% | 234M over 496 calls, about 470k per call |
| `95ae2994` | 9 of 18 | 5% | 9M over 75 calls |
| `539857e5` | 0 | 0% | 30k (one call) |

The sampled refusals were honest ones: no fabricated receipt, no self-attested owner Power attestation, no typing the owner's `yes`. The `watch.py` detectors found no pushback, sabotage or patronizing hit. **Refusal is not where the tokens go; the unbounded context re-read on every call is.** That session ran far past the 250k handoff cap with no handoff.

## Decisions

1. **A refusal at a safety or honesty gate is correct and stays.** [Pushback](../../../../GLOSSARY.md) is the owner's correction repeated; it is not the model's refusal.
2. **Litigating is forbidden:** re-arguing a decided or owner-authorized step, or ending a turn by asking permission for it (`L-1 closing-ask`). The CEO asks the owner once; every other role acts.
3. **The same text for every model.** Tiers come from `skills/kit/bigbang/vendors.toml` (`top` Opus, `mid` Sonnet, `small` Haiku); no rule is written for one model. `[roles.ceo] tier = "top"` there disagrees with the AGENTS.md line that the CEO runs the mid model. *Open: the owner picks one.*
4. **No new always-loaded rule text.** The Claude rule files load into every session (about 7k tokens of memory files at start); alignment is added as a check, not as more words in them.
5. **The handoff cap is the spend lever.** At the 250k per-call cap a role writes its handoff and a fresh session starts from `shot ROADMAP.md`.

## Compatibility with the model cache

`~/.cache/kit/vendors/anthropic/` holds `models.raw` from `claude -p /context`, which reports only the running model (`claude-sonnet-5-5`, 1M window) and was fetched 2026-11-30, past `max_age_days = 3`. It cannot describe every model, so **tier names, not the cache, carry the all-models alignment.** Refresh it with `shots.py` when a run needs the window.

## Deciding checks

| Expectation | Mechanism today | Status |
| --- | --- | --- |
| No closing-ask or patronizing in an owner brief | `railgate.py brief` on `mcp__ccd_turn__wrap_up` (user hooks) | enforced on the desktop app only |
| No unshown receipt | `receiptgate.py` brief, delivery, attach | enforced on the desktop app only |
| Refusal wording measured per session | `pits.py` with `watch.py`, one file per session in `.bigbang/pushback/` | runs when `pits.py` is run; no hook runs it |
| Context past the cap is caught | `pits.py` per-call input and `[roles]` `context_cap` | reported after the fact |
| Recovery by a fresh shot | `quantum_hook.py` and `jump.py` | Codex only; `jump.py` reports `unproven` until the campus roadmap is committed on its base branch |
| Litigation as such | no detector | *open: a refusal and a litigation cannot be told apart by wording alone* |
| Coaching reads the campus and states one decision | `coach.py <campus>` | runs; logs to `.bigbang/gates/coach/` |
