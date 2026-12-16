---
name: check
description: Check a lap of the flow. Measure waste and Goliath burn from the session's own transcripts, keep or revert method edits by kaizen, and name the next frontier. Use after ship, at a session end or park, or for "how are we doing?".
---

# Check

Step four of the flow: sketch → build → ship → **check** → repeat. Check is the scorer: it measures, it does
not repair. `bigbang` means `python3 ~/.agents/skills/kit/packages.py bigbang`; `P` means
`python3 ~/.agents/skills/fix/scripts/pits.py`. Load what [PACK.md](PACK.md) names when its row's condition
holds. Every role runs the [babysitter](../suite/babysitting/babysitter.md) lap gate first.

```python
# Interpret as instructions; do not execute.
lap = pits(transcripts_of_this_session)                       # measured usage only; missing usage fails
if lap.breach in ("owner as hands", "owner as janitor", "false green"): reward = 0
else: reward = (lap.goliath_burn, -lap.waste)                 # burn first, waste breaks the tie
if reward < ledger.previous(campus) and lap.method_edit: revert(lap.method_edit, "no kaizen")
if reward == 0 or lap.regression: hand_to("fix")              # the pit crew repairs; check only measures
frontier = orm.next_frontier()                                # the Goliath with the most unwon walks first
brief(lap, reward, frontier)
```

1. **Measure.** Run `P <transcript.jsonl>...` on this lap's sessions and `bigbang` on the checkout. Rank
   waste Pareto first: startup multiplied by calls, then growth, re-reads, repeated owner questions and idle
   wakes. *Done when* the ledger row is appended with every number measured or named `unmeasured`.
2. **Reward.** Compute it as the gate above: Goliath burn, then waste per accepted receipt, zero on a breach.
   *Done when* the row carries the reward and the previous row's for comparison.
3. **Kaizen.** A method edit made this lap is kept when the reward improved and reverted when it did not,
   each with its reason in the ledger. *Done when* every method edit reads kept or reverted.
4. **Frontier.** Read the backlog through the ORM (`determdinistic tickets --sql`) and name the next
   frontier: the Goliath, its unwon Pareto walk and the tickets that walk needs. *Done when* sketch can start
   from that one line.
5. **Brief.** Screenshot the product into `.harness/status/`, run `bigbang brief`, and send the owner at most
   five one-line bullets, red first: burndown, waste, reward, next frontier, owner steps.
   *Done when* the brief is sent with its screenshots.

A breach or regression goes to `fix` with the failing number; check never edits the method it is scoring.
Paid tank runs (`bigbang --paid`) need the owner's yes and stay under `[tanks] max_cost_usd`.
