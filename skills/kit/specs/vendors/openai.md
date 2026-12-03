# Spec: OpenAI vendor (Codex) — V1

Status: tier names and role table landed; the cold Codex run and the usage adapter's promotion are open.

## Decisions (owner)

- Models (`vendors.toml`): top = GPT-6.2 Sol or GPT-6.2 Astra (CEO, CTO); mid = GPT-6.1 Terra (goldfish at low); small = GPT-6 Luna
  (boilerplate and CLI chores). The owner's words: "elephant CTO (sol 6.2) and terra/luna goldfish"; `codex debug models` calls Astra the most capable.
- Delivery: names live where Claude's and Gemini's do (the role table in `skills/suite/shots.md`), spelled once in `vendors.toml` `names`.

## Landed

| Piece | File | Check |
| --- | --- | --- |
| Tier substrings for the goldfish cap | `skills/kit/bigbang/vendors.toml` `tiers` | `pits_test.py` RAILS_18 |
| Tier spellings, one per vendor | `skills/kit/bigbang/vendors.toml` `names` | `modules_test.py` REF_19 |
| Codex names in the role table | `skills/suite/shots.md` | same test |
| Vendor index with endpoints and verified dates | `vendors/openai.md` | `python3 determdinistic.py index` (REF-20) |
| Codex tank adapter and usage parser | `skills/kit/bigbang/tokens.py` | `modules_test.py` Codex tests |

## Compatibility facts

The [OpenAI vendor index](../../../../vendors/openai.md) records dated desktop and CLI model catalogs,
startup probes, and harness conventions. Apply the 250k CTO and goldfish handoff cap to the active run.

1. Re-read `codex debug models` per run; the dated catalogs are in the vendor index.
2. Every catalog window seen on 2026-12-01 (272k to 500k) is above the 250k CTO and goldfish handoff cap, so the cap
   holds on Codex without a per-vendor value. Re-check it when a catalog row drops below 250k.
3. Codex reads `AGENTS.md` and does not follow its links, like Antigravity: the behavioural digest stays inline.
4. Skills publish through `agents/openai.yaml`; `allow_implicit_invocation: false` keeps a catalog skill explicit-only.
5. Docs map: `https://learn.chatgpt.com/docs/llms.txt`; every page has a Markdown twin at `/docs/<slug>.md`.

## Boundaries

- Always: spell a tier once, in `vendors.toml`; keep the role table and `names` in sync; read the model list from `codex debug models`.
- Never: fork the behavioural model for Codex; claim a Codex result from the oracle-only tank card.

## Success criteria

1. `python3 -m unittest skills/kit/bigbang/modules_test.py` fails when a vendor tier name is missing from the role table.
2. `python3 determdinistic.py index` fails on a `vendors/*.md` file with the wrong header or a malformed `verified` date.
3. A cold Codex session in the repo applies the lap gate and starts its CTO on a top-tier model: open until a saved run exists.

## Open

1. Save the indexed documents in `docs/openai/`.
2. Promote the Codex tank from unmeasured after one passing saved paid run.
