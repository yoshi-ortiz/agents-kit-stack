# RAILS-5 · wake budget

1. Run `fix pits` on the homelab CTO transcript dc670d33 ([output](pits.txt)): 10 peer wakes, 9 goldfish deliveries.
2. It fails, naming the wake budget breach. Deliveries are the larger of child wakes and `ledger end` calls.
3. The tagged test `test_RAILS_5_peer_wakes_above_deliveries_fail` holds the rule: one peer wake per delivery passes, a second fails.
