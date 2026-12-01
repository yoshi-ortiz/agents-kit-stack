# Prototype

Flow: prototype · Skill: bigbang

`bigbang` below means `python3 ~/.agents/skills/kit/packages.py bigbang` (the kit skill every agent shares); there is no `bigbang` on PATH.

Prototyping comes before a ticket has a test: it settles what the owner will see.

1. **Brief.** A new project or feature without an approved shape runs `bigbang sketch`. Fill `sketch/BRIEF.md`
   from what the owner asked in this conversation, one plain line per need. Never mine old transcripts for quotes.
2. **Prototype the visible part first.** Use a wireframe, a static mock or the UI against fake data, viewed in
   a headless browser at desktop and phone width. Save screenshots beside the brief.
3. **Settle choices by experiment.** A choice a prototype can settle gets prototyped both ways and decided
   from what was observed. Only product or preference choices go to the owner, batched in one brief.
4. **Hand off to build.** Each approved behavior becomes one `ROADMAP.md` ticket with `entry:` and `visible:`.
   The approval is the commit's `Owner-Approved` trailer. Then `loop.md` builds it.

Browsers here follow `[devenv]`: headless, at most `browsers` at once.
