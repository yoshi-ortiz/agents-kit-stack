kind: cli

# RAILS-17 · receipts fit the work

1. A live ticket's `journey.md` names `kind: ui|cli|fix|upgrade`, and `bigbang --only splendor` checks that kind's evidence ([test output](unittest.txt)).
2. `kind: fix` without `red.txt` and `green.txt` fails, and passes once both are committed. `kind: upgrade` needs `before.txt` and `after.txt`. An unknown kind fails, naming the kinds.
3. A receipt without a `kind:` line keeps the old rule (any capture), so existing receipts stay live. Loop step 6 now names each kind and its evidence.
