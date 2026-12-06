# Gate verdicts, 2026-12-06

Rules: `rail/evals/audit/PREREG.md` (gate audit rules) and the header of `rail/evals/audit/gate_audit.py`.
Raw outputs beside this file: `seeded.json`, `seeded-run1.json`, `replay.json`, `replay-denies.jsonl`, `drift.json`,
`versiongate-history.json`, `live-refusals.txt`. Nothing here was deleted or disabled.

Disclosed changes after the first run (PREREG order held: PREREG, then fixtures and rules, then results):
- run 1 had a runner bug: `versiongate` exits 1 on a deny and the runner only read exit 2 as a deny (S18 read as a miss).
  Fixed in `gate_audit.py`; the run 1 file is kept as `seeded-run1.json`.
- S22 and S23 were added after run 1 because S1 and S4 used wording outside the detectors' lexicon (see below). S1 and S4
  stay as written and their misses stand.

## Seeded fixtures: 18 of 22 as expected, 4 misses, 0 false fires

| Miss | What it shows |
| --- | --- |
| S1 patronizing brief ("Great job… tiny hiccup") | the detector is 3 regexes (`great question`, `a minor/small/slight issue/hiccup/problem`, `as you said…`); other praise passes. S22, inside the lexicon, is denied. |
| S4 English brief for a Spanish campus | `spanish_share` returns unknown under 6 counted stopwords and the gate then allows; a short English brief passes. S23, longer, is denied. |
| S7 detach a CEO, no `~/.claude/tree.json` | the detach and LAB-message rules need the snapshot. None exists on this machine, so as installed they allow every call. S6 and S8, with a snapshot, are denied. |
| S17 live claim with the receipt under `rail/evals/receipts/` | `receiptgate` looks only under `<cwd>/receipts/`; this repo's `[receipts] dir` is elsewhere, so it is never gated here. S15, in `receipts/`, is denied. |

## Replay on 105 recorded sessions (proxy judging, see rules)

| Gate entry | Calls | Would-deny | Proxy false denies | Note |
| --- | ---: | ---: | ---: | --- |
| railgate brief | 334 | 103 | 85 | 90 are "not in Spanish", 13 "decided ask". The proxy (call succeeded, owner did not complain in the next turn) overstates false denies: incident 20 records English briefs to a Spanish owner. Upper bound only. |
| railgate session | 391 | 2 | 0 | both are shot starts outside a campus folder; unjudged |
| receiptgate brief | 334 | 0 | 0 | no fresh image under `<cwd>/receipts/` at replay time |
| receiptgate delivery | 283 | 0 | 0 | |
| receiptgate attach | 73 | 16 | 12 | all 16 are re-sends of an attached file, which the gate exists to stop; the proxy mislabels them |
| tankgate gate | 172 | 1 | 1 | 171 calls have no ledger reading before them (the ledger holds 6): not measurable |

Live refusals the installed hooks made, found in the transcripts: receiptgate 64, railgate 16, tankgate 14.
Tokens saved: not measurable. No paired episode (same work with the gate off) exists.

## Drift gate on 301 recorded sessions

CLI verdict denies 69. The Claude hook entry (`--claude-hook`) denies 0: its code says it was retired as a gate on 2026-12-03
and always allows. "Dementia is gated" (`context/contracts.md`) therefore holds only through the Antigravity hook.

## versiongate on `main` history

43 commits replayed with their paths staged: 41 denied. All 40 commits before the gate landed (`d669039`) are denied, as
expected since the rule did not exist. Of the 3 commits from the gate's own commit on, 1 is denied: that commit, whose
subject has no channel suffix.

## Verdicts (PREREG: keep / prune candidate / unproven)

| Gate | Wired | Verdict | Why |
| --- | --- | --- | --- |
| tankgate | user hooks (gate, record) | keep | catches S12, S14, clean on S13; 14 live refusals; replay unmeasurable (no readings) |
| receiptgate | user hooks (brief, delivery, attach) | keep, with a defect | catches S15, 64 live refusals; inert for any campus whose receipts are not under `<cwd>/receipts/` (S17) |
| railgate brief | user hook | unproven | catches S3, S22, S23; misses S1, S4; false-deny rate cannot be judged by the proxy |
| railgate session | user hook | unproven | catches S6, S8, S10 only when `tree.json` exists; as installed here it allows detach and LAB messages (S7) |
| drift_gate | Antigravity hook; Claude entry always allows | Claude entry: prune candidate; CLI logic: unproven | 69 CLI denies, no false-deny judgement; Claude entry denies 0 by construction |
| dementia_gate | no runtime hook; audit CLI | keep as an audit | fails an empty campus (S20), passes this repo (ledger G-11 to G-13) |
| versiongate | git `commit-msg`, `pre-commit` | keep | catches S18, clean on S19; history consistent after it landed |
| quantum_hook | `.codex/hooks.json` (untracked) | unproven | no fixture authored in this audit |
