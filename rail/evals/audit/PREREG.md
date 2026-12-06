# Pre-registration: claims audit

Fixed before any audit result exists. A later edit to this file is a breach unless the commit says so and the
final report names it. Words: [GLOSSARY.md](../../../GLOSSARY.md). Plan owner: the audit branch `docs/claims-audit`.

## Claim under test

"Run once, cured for life": after one `bigbang` run no antipattern in
[antipatterns](../../../context/antipatterns.md) reaches the owner.

## Pass bar

Computed from raw session transcripts, never from a cooking record or an agent's own word.

1. owner-as-hands count = 0 and owner-as-janitor count = 0 across the last `[cured] window` sessions (10) of one campus.
2. tokens per accepted receipt (input tokens in the window divided by receipts committed in it) is at most the median
   of the same ratio over the campus's sessions before 2026-12-02.
3. The campus was not used to tune any gate or rule in this repo. A campus that was is labelled `tuned-campus`.

## Verdict ladder

| Evidence | Verdict allowed |
| --- | --- |
| fewer than 10 sessions, any campus | `not refuted` or `refuted`, never `cured` |
| 10 or more sessions, `tuned-campus`, bar met | `not refuted on a tuned campus` |
| 10 or more sessions, held-out campus, bar met | `cured on this campus for this window` |
| bar missed in any row | `refuted`, and the docs say so |

The cold proof in this audit is one session on `homelab-infra`, a `tuned-campus`. It can only return
`not refuted` or `refuted`.

## Claim verdicts

- `backed`: the claim's falsifier exited 0 on a recorded sha and its raw output file is committed under
  `rail/evals/audit/<date>/`, cited in `last_run`.
- `provisional`: the only evidence is a cooking record or a hand-read result.
- `unfalsifiable`: no falsifier is named, or none can fail.
- `refuted`: the falsifier exited non-zero or the raw numbers contradict the claim.
- Words "cured", "live", "kept" and "dementia cure" in docs must cite a `backed` claim id or be downgraded.

## Owner repeat counting rule

An owner repeat is an owner message that restates an earlier owner instruction after the agent has acted on the first.
Match mechanically: the same normalised imperative (lowercased, punctuation stripped, ticket ids kept) appears in two
owner messages of one campus session chain with at least one assistant turn between them. Count from the verbatim
file `context/requirements.md` and from owner turns in transcripts; report both counts separately, never merged.

## Gate audit rules

Per gate, over every recorded call the replay can reconstruct:

- **deny**: the gate's hook entry exits 2 on that payload.
- **false deny**: a deny on a call the transcript shows was legitimate (its result was accepted, the owner did not
  object, and no breach label applies). Judged by a fixed rule list written in the audit output before replay.
- **false-deny ceiling**: at most 5% of denies on recorded calls, and 0 on the seeded clean fixtures.
- **catch**: on a seeded fixture written from the antipattern text, the matching detector fires. Required: at least
  1 catch per antipattern the gate claims to cover, and 0 fires on clean fixtures.
- **tokens saved**: reported only where paired episodes exist; otherwise `not measurable`. Never estimated.

Verdict per gate:

- `keep`: catches at least one seeded breach and is within the false-deny ceiling.
- `prune candidate`: catches no seeded breach and no paired episode shows an input-token drop.
- `unproven`: anything else, including a gate with no wiring found. Nothing is deleted by this audit.

## Out of scope and not run by design

- Other-vendor blind labeling (owner declined; no transcript content leaves the machine). Reported `not run`.
- Whether "cured for life" stays a goal or a fact, the headline wording and the promise scope: the owner's.
