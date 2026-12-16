# Tone & Durable Report Sink

Trigger: every agent reply in chat, or before pruning heavy **worktrees** and **transcripts** to prevent **waste**.

Technical precision belongs in a lightweight **durable report sink** (not a disposable cache—a distilled artifact ledger that survives worktree and transcript pruning), while the chat thread stays short, plain, and focused on **Goliath** gaps vs session progress to eliminate **waste**.

## Terminology: Why "Durable Report Sink" (Not "Cache")

A *cache* is disposable and recomputable; a *durable report sink* (`docs/health-reports/`) is the compact, permanent record of technical diagnostics, codebase health, and receipts. Flushing reports to the sink **before** pruning heavy `.worktrees/` and raw `.jsonl` transcripts keeps disk footprint small without losing what the session proved.

## Chat Brevity & Frontier Logo Rule

Trigger: formatting any reply to the chat thread.

```csv
content_class,chat_thread,durable_sink,examples
gaps_and_progress,yes (<= 14 lines),optional,"Gaps closed, failing test, next action"
technical_report,no (1-line pointer only),yes (`docs/health-reports/<session>.md`),"Stack traces, codebase health dumps, raw diffs, audit tables"
frontier_logo,yes (keep inline),yes (`docs/health-reports/<session>.md`),"fable, astra, or explicit frontier milestone logos"
```

```python
# Interpret as instructions; do not execute.
if is_frontier_logo(reply, markers=("fable", "astra")):
    write_sink(reply, path=f"docs/health-reports/{session_id}.md")
    emit_chat(reply)                                          # stays in BOTH chat and durable sink
elif len(reply.splitlines()) > 14 or len(reply) > 1600 or is_technical_report(reply):
    sink_path = write_sink(reply, path=f"docs/health-reports/{session_id}.md")
    emit_chat(summarize_gaps_vs_progress(reply, pointer=sink_path))
else:
    emit_chat(reply)
```

## Prune-Safe Worktree & Transcript GC

Trigger: closing a lap, landing a branch, or running worktree/transcript cleanup ([worktrees](../domain-snob/worktrees.md)).

```python
# Interpret as instructions; do not execute.
if not sink_flushed(session_id, branch):
    flush_summary_to_sink(transcript, worktree, path=f"docs/health-reports/{session_id}.md")
if worktree.merged_or_abandoned and sink_flushed(session_id, branch):
    prune_worktree(worktree)                                  # safe to delete heavy checkout
    prune_raw_transcript(transcript)                          # safe to drop multi-MB/GB raw log
```

## Enforcement Seam

- **Runtime gate:** `_check_chat_brevity` in [behavioral_outcomes.py](../../fix/scripts/behavioral_outcomes.py) enforces the line/char ceiling and routes overflow to `docs/health-reports/`.
- **Single owner:** Chat formatting and sink routing live in `behavioral_outcomes.py`; worktree lifecycle lives in [worktrees.md](../domain-snob/worktrees.md).
