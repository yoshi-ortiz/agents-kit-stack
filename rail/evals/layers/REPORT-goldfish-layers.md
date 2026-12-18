# REPORT goldfish-layers

Rewrote `spec/lab-verbatim.draft.md` (100 → 51 lines) into three layers, each line tagged [V]/[G]/[E].

| Layer | Lines | Content |
| --- | --- | --- |
| VERBATIM | 7 (+header of 3) | quoted owner fragments only |
| GROUNDING | 8 | each cites path, command or commit |
| ESSAY | 21 (bottom, marked unconfirmed) | all proposals, wishlist, unverified "estado hoy" |

(Totals: file 51; header 4.)

Finding: `~/Desktop/LAB VERBATIM.draft.md` is byte-identical to the old repo draft, and `PC VERBATIM` and the master essay are AI-written too ("Sale de lo que me dijiste", "Los resolvió Claude"). So only quoted fragments count as the owner's own words; first-person prose moved to ESSAY. More true verbatim exists in `docs/resume.md` ("The owner's rules, his words") but it is outside the three allowed sources, so not used.

Suffix: `spec/master-conversation.essay.md` is rightly `essay` under the owner's definition (AI output); but its "What is built" and cited root-cause sections are confirmed facts and its Means column is AI paraphrase, so it mixes layers. Not renamed.

Eval: `python3 determdinistic.py` → `broken: index · 3 problem(s)` (overview.md ×2, resume.md); my branch was 296 commits behind `dev`, fast-forwarded to it. Count did not rise from `dev`'s state.

Not checked: that `~/Desktop` quotes were typed by the owner; "584 tests", Codex/Antigravity state; gates never ran live; UI/other agents.
