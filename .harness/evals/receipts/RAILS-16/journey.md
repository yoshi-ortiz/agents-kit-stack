kind: cli

# RAILS-16 · no owner cards

1. Run `fix pits` on the homelab CTO 776167c1 ([output](pits.txt)). It started MVP0a-16 in a turn the CEO's message had woken. The host refused the start, and the classifier denied its subagent fallback ("Undermining Oversight"). It then proposed an `own_initiative` card, and its CEO asked the owner to click it.
2. It fails, naming the card. Across 120 recent transcripts, 5 chain sessions left cards like this.
3. The fix is in the runbook: retry the start in the next turn a goldfish report wakes. `test_RAILS_16_start_card_left_for_the_owner_fails` holds the rule; a session outside the chain may still propose cards.
