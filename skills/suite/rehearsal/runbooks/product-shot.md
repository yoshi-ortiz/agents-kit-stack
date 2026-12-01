# Runbook: product shot

A still or a short GIF of a real surface for a feature card, a site hero, an App Store image or a help article. It is the real product, rendered headless, framed with Stageshow's rules.

1. **Decide the medium and the place.** Still or GIF; where it sits and how wide it is shown (Stageshow `references/framing.md`, Small formats and the page). Design at that size: a hero beside copy is about 720×340, a card 400×300.
2. **Crop to the story.** Stage only the surface the story happens in, at a size that runs one edge off the frame when the window is larger than the shot: the window is never shrunk into a card with air on four sides. Use the stage size to crop; never scale a frame down.
3. **State it with fixtures.** `set` the state that tells the story, with real words only where the eye lands (Stageshow `references/craft.md`, Restraint). Time comes from `FlowStage.now`.
4. **Poster first.** The poster is the payoff, with the result left on screen. For a GIF, three to five beats; each `press` gets a cursor and a press ring in the GIF automatically.
5. **Render light and dark,** `flow.py run <journey> --rerun`, and read the frames beside the gold.
6. **Glass and materials:** a headless frame shows them over nothing. For a shot whose subject is glass, capture it live over a chosen backdrop in a sandbox ([live.md](live.md)) and say so in the hand-over.

| You see | Do |
|---|---|
| The window floats with empty margins | Stage a smaller size so the window runs off an edge, or fill the stage with the window |
| Filler text where the eye lands | Move the real words to the subject; quiet the rest |
| The GIF cuts abruptly between beats | Lengthen the hold before the cut; headless beats are settled states |
| The shot needs a desktop backdrop | Live capture in a sandbox; never paint one behind a headless frame |
