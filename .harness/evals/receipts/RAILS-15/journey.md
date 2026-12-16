# RAILS-15 · parallel goldfish

1. In homelab-infra (`[loop] swe = 3`), run `fix pits` on the cto-mvp0 transcript 3b595b51 ([output](pits.txt)). After its fourth goldfish, peer-woken turns refused `start_session`, and it ran 6 background subagents, starting each only after the previous one reported. The MVP to ALPHA CEO named this as the main thing slowing it down: "un goldfish a la vez".
2. It fails: `the cto started 6 with none running while [loop] swe allows 3`.
3. Two parser fixes make it visible. A subagent's `[Subagent hand-back]` is a delivery, not a peer wake. Every session a CTO starts is a goldfish, whatever its title says.
4. The tagged test `test_RAILS_15_cto_running_goldfish_one_at_a_time_fails` holds the rule: two goldfish started together pass, and with no guardrail (swe 1) serial runs pass.
