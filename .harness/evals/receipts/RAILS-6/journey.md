# RAILS-6 · nested goldfish

1. Run `fix pits` on the homelab CTO transcript that ran 9 goldfish as `Agent` subagents ([transcript](pits.txt)).
2. It prints `goldfish nested 0 · subagent 9 · refused starts 0` and fails, naming the missing nested starts.
3. The tagged test `test_RAILS_6_goldfish_subagents_without_a_refused_start_fail` holds the rule: a subagent is fine only after a refused start.
