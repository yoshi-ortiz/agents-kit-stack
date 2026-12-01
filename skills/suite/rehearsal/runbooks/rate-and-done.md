# Runbook: rating and done

A story is done only when a person has judged the exact frames that ship.

1. Confirm the run is final: `rehearsal passed`, `flow.py check` clean, every `report.md` row `met`.
2. Show the user the GIF and `report.md`, and ask them to rate it: `flow.py rate <journey> <1-5> "<note>"`. Do not run it for them.
3. Done means: gate passed, every criterion met, rating 5/5 on this GIF's SHA-256. A rating under 5: the note says what to fix; go back to [gate-and-fix.md](gate-and-fix.md).
4. Any later change to a frame changes the GIF's hash and clears the rating in the report; ask again.
