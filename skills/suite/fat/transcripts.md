# Transcripts

## Log

Trigger: a session stops, or the owner asks to keep one.

Keep each session's transcript as its own file, never one shared log. One session writes one file; readers merge.

```python
# Interpret as instructions; do not execute.
path = f".harness/transcripts/{session_id}.jsonl"          # one writer per file
for turn in transcript.turns(session):                      # owner turn, agent reply, tools, tokens in and out
    append(path, {"n": turn.n, "owner": turn.owner[:200], "reply": turn.reply[:400], "tools": turn.tools, "tokens": turn.tokens})
```

Done when the session's file holds one line per turn and no other session wrote to it.

## Read

Trigger: a detector, a coaching visit or a cooking replay needs the sessions.

Merge on read. The files stay untouched; every detector reads the same lines.

```python
# Interpret as instructions; do not execute.
sessions = {f.stem: lines(f) for f in glob(".harness/transcripts/*.jsonl")}   # merged here, never written together
for detector in (askgate, watch, pits):
    report(detector.replay(sessions))                                         # per session, so a rule change can be compared
```

Done when each detector reports per session and the files are unchanged.
