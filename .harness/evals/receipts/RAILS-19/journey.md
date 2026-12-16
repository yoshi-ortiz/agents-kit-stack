kind: cli

# RAILS-19 · progress is visible

1. Homelab's burndown has read `live 0/4` all day while 14 child tickets (MVP0a-2 to MVP0a-15) shipped. Their ids sit outside `[ids] pattern`, and the id check skipped indented bullets ([output](roadmap.txt)).
2. Now each of the 16 child lines fails, naming the id. With the children added to the pattern, the burndown counts 20 tickets with no fails, each child inheriting its parent's `entry:` and `visible:`.
3. `test_RAILS_19_child_tickets_count_and_hidden_ids_fail` and the determdinistic parent test hold the rule.
