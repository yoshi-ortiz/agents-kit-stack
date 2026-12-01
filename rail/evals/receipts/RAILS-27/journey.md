kind: cli

# RAILS-27 · the tank is context

1. Owner, 2026-11-30: "the tank emptied before delivery, we're on dementia". `fix pits` on the homelab CTO d109f52f ([output](pits.txt)): 200 calls, 45.9M input, 100% conversation growth. Its context climbed from 77k to 362k and 39% of its input was spent above 300k.
2. It fails, naming the calls and the share of input above 250k. 6 of 120 recent transcripts break the cap, with 8 to 88% of their input above it.
3. Runbook rule: at 250k a CTO writes its handoff in its report and ends its turn, and the CEO starts a fresh CTO. `test_RAILS_27_cto_context_past_the_cap_must_hand_off` holds it; a CEO is not capped, since it is the owner's session.
