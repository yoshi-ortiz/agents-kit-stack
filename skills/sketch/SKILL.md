---
name: sketch
description: Sketch the next frontier of a Goliath with the owner. Reuse what the domain index already holds, prototype what the owner will see, and turn approved behaviour into frontier tickets. Use to start a Goliath, after check names a frontier, or when the owner asks for something new.
---

# Sketch

Step one of the flow: **sketch** → build → ship → check. Sketch details the **frontier** and nothing past it;
a ticket drafted ahead is **waste**. `bigbang` means `python3 ~/.agents/skills/kit/packages.py bigbang`.
Load what [PACK.md](PACK.md) names when its row's condition holds. Every role runs the [babysitter](../suite/babysitting/babysitter.md) lap gate first.

```python
# Interpret as instructions; do not execute.
goliath, frontier = bigbang_brief().next_frontier             # check named it; a new Goliath starts empty
if not goliath: ask_owner_once("which Goliath, and what does the owner see when it is won?")
for need in frontier.needs:
    need.home = domain_index.find(need)                       # other campuses' declarations
    if need.home: link(need, need.home)                       # reuse beats rebuild
if any(open_choice(n) for n in frontier.needs): settle_by_prototype_first()
proceed("tickets")
```

1. **Frontier.** Read the Goliath and frontier from `bigbang brief`. *Done when* both are named in one line.
2. **Reuse.** Read the other campuses' `guardrail.toml` and backlog. Link each need to the campus and path that already holds
   it, or mark it new. *Done when* every need is linked or marked new.
3. **Brief.** `bigbang sketch` opens `sketch/BRIEF.md`. Fill one plain line per need, from what the owner
   said in this conversation. *Done when* each line maps to one need.
4. **Prototype.** Build the visible part first: a wireframe, a static mock or the UI on fake data, viewed
   headless at desktop and phone width; save screenshots beside the brief. Settle a choice a prototype can
   settle by building it both ways. Product and preference choices go to the owner in one batch.
   *Done when* the owner has seen the screenshots and said what the frontier shows.
5. **Tickets.** Each approved behaviour becomes one ticket in the campus's own backlog convention, with
   `entry:` (where the user starts), `visible:` (what they see when it works) and its Goliath link. Commit
   with `Owner-Approved: <owner>` and the owner's words. *Done when*
   `python3 ~/.agents/skills/suite/determdinistic/determdinistic.py tickets <backlog>` indexes every new ticket
   with its Goliath link, and `build` takes the first.

The Pareto walks of the Goliath are written here, once: the few end-to-end walks that prove most of its
value. Every ticket advances one of them.
