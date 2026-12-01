kind: cli

# RAILS-20 · one chain, no zombie services

1. A day-old homelab chain woke on 2026-11-30 01:17. Its CTO cto-mvp (67759ce2) had started `hot-tunnel.sh` as a background task on 2026-11-29 02:04. The tunnel died with exit 255, the notice woke the CTO, and the CTO's turn end woke its CEO ([output](pits.txt)).
2. `fix pits` fails each background task that outlives two wakes, naming the command. That CTO also still holds SSH tunnels, which is why it refused to archive.
3. The babysitter runbook now says a cold CEO shot archives the earlier chain, and services run through the campus task runner. `test_RAILS_20_background_service_outliving_two_wakes_fails` holds the rule; a task that ends within a wake passes.
