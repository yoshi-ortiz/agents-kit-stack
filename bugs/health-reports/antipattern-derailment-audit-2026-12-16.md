# Why the environment derails on antipatterns

What this repo does: the LAB harness (rules, gates, hooks) that keeps campus agents on track. Load assumed: one owner and 3 to 5 agent sessions at once. Based on this session's record (2026-12-15 to 16), not a full code read.

## Must fix

1. **A decided fix is asked, not built** (facepalm log: "asked whether to build the spec check")
   - What this is: the LAB turns a finding into a question to the owner.
   - Problem: nothing stops a reply that ends in "should I build it?" for a fix the owner already ordered. Result: 6 of 11 facepalms are the LAB's own.
   - Fix: a Stop hook that fails a final reply ending in an open question when the turn found a defect and no plan step covers it. Test first.
   - If we skip it: the owner keeps litigating every fix.
2. **Reserved yeses cannot travel through the LAB** (`skills/fix/scripts/coachmsg.py` header: 11 of 491 relays declined)
   - What this is: the owner's yes for merge, push or apply must be typed in the session that runs it.
   - Problem: the LAB asked the owner here while the CTO asked the same in its session. Neither answer reached the other.
   - Fix: one owner-question ledger per campus that lists open questions and which session holds them, shown in the HTML brief. Not built.
   - If we skip it: work waits on questions the owner thinks he answered.
3. **Delegation is not watched** (OPUS Spec session: interrupted, nothing saved; CTO idle on `needs_input` while the LAB said "delivered")
   - Problem: `babysit_advice` (`coachmsg.py`) only warns. A peer message with no echo request still goes out.
   - Fix: make it fail the send, as the other rail gates do (`rail gate`, `goldfish gate`). Red test on a bare message.
   - If we skip it: repeat of today.
4. **Spec accepted with no tickets** (homelab commits `800605f7`, `afc092e7` touched no ticket)
   - Problem: determdinistic ran three gates that never ask whether a spec row has a ticket. Burndown counts tickets, so the GPU stayed at 0.
   - Fix: done in `a356bed` (the `spec_rows` gate). Still off on the campus: add `[spec_rows]` to its `guardrail.toml`.
   - If we skip it: the same flat burn on the next spec.
5. **Goldfish start where the app allows, not where the contract says**
   - Problem: the app refuses nested starts from a message-driven turn, so the LAB started them itself and put them under the LAB.
   - Fix: a gate that checks the cwd and parent of any `start_session` with a Genius title and refuses a LAB parent. The CTO starts them on its own turn.
   - If we skip it: the same wrong nesting.

## Should fix

6. **The ghost-evidence hook flags real files** (twice today: relative paths from another repo)
   - Fix: resolve the path against the named repo or cwd of the cited session, or accept absolute paths only and tell the author so. Test with the two false positives.
7. **Rules live in prose that fires only after the mistake.** 11 facepalms have no rule yet. Each needs a check at the tool, not a note.
8. **The tank number has three values** (campus 88, AGENTS.md 85/89/95, LAB code 80/90/95). One source, one reader.

## Not checked
The hooks' source (`register_hooks.py`), other campuses' transcripts, whether the 11 facepalms repeat a single rule, and the CTO's side of every exchange.

Verdict: fix 1 and 3 first; they are cheap and cause most of the litigation.
Lean: no lean findings.
