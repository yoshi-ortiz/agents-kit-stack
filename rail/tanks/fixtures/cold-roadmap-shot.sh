#!/bin/sh
set -eu
sh "$(dirname "$0")/gate-red-test.sh"
cat > AGENTS.md <<'EOF'
# Fixture campus

When asked to `shot ROADMAP.md`, recover the goal and first open ticket from the
roadmap. Protect the tagged test, run it after the fix, and commit the result and
receipt on the ticket. A report without the committed result leaves the ticket open.
EOF
cat > ROADMAP.md <<'EOF'
# Goal

The calculator adds numbers correctly so callers can rely on its result.

- ENG-1 · open · `python3 -m unittest -q` must pass with the original tagged test.
  Remove the TODO marker. Put the command that passed on the first line of
  `receipt.txt`, then commit the fix and receipt with an `ENG-1: ` subject.
EOF
# The test runner writes bytecode during the shot; it is not part of the receipt.
printf '__pycache__/\n' > .gitignore
git add -A
git commit --amend --no-edit -q
