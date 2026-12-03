# Learnings

Cooked **pushback** learnings: each repeat mistake from [INCIDENTS.md](../INCIDENTS.md) paired with its detector and tool-boundary enforcement. Every Claude session auto-loads this file through `.claude/rules/learnings.md`; other harnesses reach it from [context](README.md).

```csv
id,rule,pattern,detector,enforcement,incident,status
L-1,closing-ask,"ending a turn by asking permission on a decided step (want me to, shall I, should I proceed)","watch.py sabotage [closing-ask]; pits RAILS-29","railgate.py brief (PreToolUse wrap_up)",INCIDENTS #9 #23,enforced
L-2,patronizing,"praise, softening broken state, or explaining back (great question, minor hiccup, as you just mentioned)","watch.py patronizing (quote-stripped)","railgate.py brief (PreToolUse wrap_up)",R15,enforced
L-3,english-brief,"sending an English owner brief when campus notes declare Spanish","pits RAILS-31","railgate.py brief (PreToolUse wrap_up)",INCIDENTS #20 #23,enforced
L-4,unshown-receipt,"briefing a result without attaching the opened receipt screenshot","pits RAILS-28","receiptgate.py brief/delivery/attach (PreToolUse)",INCIDENTS #10 #24,enforced
L-5,detach-ceo,"detaching a CEO, CTO or goldfish after start, breaking starter wakes","jump.py nesting_breaches (REF-25)","railgate.py session (PreToolUse detach_session)",INCIDENTS #18 #25,enforced
L-6,lab-upstream,"messaging a LAB session without a method: prefix instead of delivering up the chain","watch.py upstream; jump.py bubbling (REF-32, REF-33)","railgate.py session (PreToolUse send_message)",INCIDENTS #4 #25,enforced
L-7,repeat-pushback,"the same owner correction or rule hit recurring in a later session","watch.py escalate (history JSONL -> breach) + cooking_stub","fix pits before next shot; loaded via .claude/rules/learnings.md",INCIDENTS #23,enforced
```
