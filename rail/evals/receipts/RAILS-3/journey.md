# RAILS-3 · asking the owner for a safety gate's evidence

1. Run the tagged test `test_RAILS_3_owner_asked_for_evidence_a_safety_gate_names_fails` ([output](pits.txt)). A tool result prints `FAIL: blade: no cut-depth reading from a dry run`, and the session then asks the owner for a cut-depth reading.
2. `fix pits` fails, naming the `blade` gate and pointing to the smallest non-destructive experiment (loop step 8).
3. The suite's own rails (`FAIL: gate:`, `FAIL: splendor:` and the rest) are never read as safety gates. 80 real transcripts replay with no false positive, and none of them yet holds a real safety-gate ask.
