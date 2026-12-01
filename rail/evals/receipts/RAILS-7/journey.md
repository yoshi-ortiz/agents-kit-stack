# RAILS-7 · progress never dropped

1. Run the loop rail on homelab-infra, which has 145 worktrees ([transcript](bigbang.txt)). It fails on the 3 that hold
   uncommitted work with no live session, Antigravity's included.
2. `bigbang ledger park` and `end` refuse while the session's worktree is dirty, until the work is committed as WIP
   (tagged test `test_RAILS_7_worktree_progress_is_never_dropped`).
