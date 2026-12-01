# RAILS-1 · splendor gate

1. In this repo, run `bigbang --only splendor`. It prints `splendor: 4/4 checks hold`
   ([transcript](splendor.txt)).
2. Add a stray file (`touch scratch.txt`) and run it again. The gate fails on `homes`, naming `scratch.txt`.
3. The tagged test `test_RAILS_1_splendor_gate_fails_on_strays_leftovers_and_bare_receipts` also fails the
   gate on a live TODO and on a receipt without a capture.
