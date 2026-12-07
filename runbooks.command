#!/bin/sh
# Double-click to open the runbook editor. It keeps serving, rebuilds the page when a runbook changes, and restarts if it stops.
# Ctrl+C or closing the window quits. A second double-click just opens the page again.
cd "$(dirname "$0")" || exit 1
url="http://127.0.0.1:8765/"
if curl -s -o /dev/null "$url"; then open "$url"; exit 0; fi
trap 'exit 0' INT TERM
( for _ in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null "$url" && open "$url" && exit 0; sleep 1; done ) &
while true; do
  ./runbooks.py
  echo "The editor stopped. Restarting in 2 seconds. Ctrl+C quits."
  sleep 2
done
