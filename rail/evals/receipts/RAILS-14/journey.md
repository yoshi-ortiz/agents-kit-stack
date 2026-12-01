# RAILS-14 · armed wake

1. Run `fix pits` on the homelab CEO shot da03ebef ([output](pits.txt)). It started a CTO and ended its turn with no wake armed.
2. It fails, naming the role and both ways to arm a wake.
3. The tagged test `test_RAILS_14_chain_started_without_a_wake_fails` holds the rule: `ScheduleWakeup` passes, and a session with no chain role that starts a session passes.
