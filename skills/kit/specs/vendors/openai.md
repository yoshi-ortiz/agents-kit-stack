# Spec: OpenAI vendor (Codex) — V1

Status: tier names and role table landed; the cold Codex run and the usage adapter's promotion are open.

## Decisions (owner)

- Model tiers (`vendors.toml`): top = GPT-6.2 Sol or GPT-6.2 Astra; mid = GPT-6.1 Terra; small = GPT-6 Luna.
  The current shots table assigns the CEO to mid, the CTO to top at medium, and the goldfish to mid at low or small for CLI chores and boilerplate. The manifest still says `top` for the CEO. Resolve that policy conflict before claiming role parity.
- Delivery: names live where Claude's and Gemini's do (the role table in `skills/suite/fat/shots.md`), spelled once in `vendors.toml` `names`.

## Landed

| Piece | File | Check |
| --- | --- | --- |
| Tier substrings for the goldfish cap | `skills/kit/bigbang/vendors.toml` `tiers` | `pits_test.py` RAILS_18 |
| Tier spellings, one per vendor | `skills/kit/bigbang/vendors.toml` `names` | `modules_test.py` REF_19 |
| Codex names in the role table | `skills/suite/fat/shots.md` | same test |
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

## Behavioral compatibility on main and dev

Reviewed at `83cbc3d` on 2026-12-03. The Antigravity baseline is the digest cold run (`1d326cd`), the Gemini 4 role and session mechanics (`b4dd64e`), and the transcript adapter (`741b2a0`). The Claude baseline is the model and harness index (`c6d70f2`) plus the shared five-pillar gate and Claude rule imports (`e12d013`). The newer nesting contract (`f857592`) applies to both.

| LAB expectation | Codex support and deciding check |
| --- | --- |
| Cold CEO recovers the Goliath before dispatch | [Codex loads the AGENTS.md chain](https://learn.chatgpt.com/docs/agent-configuration/agents-md). The startup probe in the vendor index confirms the inline digest is available and linked prose requires a read. A fresh campus run with only `shot ROADMAP.md` must name the goal and reuse evidence before dispatch, and recover the same goal after compaction. |
| Core skills are visible and catalog skills are explicit-only | [Codex skill metadata](https://learn.chatgpt.com/docs/build-skills) supports an explicit invocation policy. The existing startup probe saw the core description and omitted the explicit-only catalog description. A real run must still invoke the chosen skill and leave evidence of using it. |
| CEO, CTO and goldfish stay in the campus chain | [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) support role model and effort settings. The desktop shots runbook distinguishes app chats from nested subagents. A receipt must prove the actual parent, campus working directory, model, effort and delivery wake at each hop. Peer chat visibility alone does not satisfy the nesting contract. |
| Gates hold at the action they protect | [Codex hooks](https://learn.chatgpt.com/docs/hooks) support explicit denial on covered tool calls. A malformed response or timeout can let a call run. Prove denial on the actual edit and dispatch paths and keep the Git receipt check. A `Stop` hook can request continuation; it does not serve as the owner brief gate. |
| The agent speaks as a peer and keeps working within authority | The reported Claude 5.5 failure is moral patronizing paired with premature stopping on allowed work. Replay that episode on the pinned models, retaining the quoted line, the available next action and the subsequent tool call or stop. The existing phrase detector covers praise, softening and explaining back. A phrase-only pass cannot prove the agent completed permitted work. Record actual permission or policy denials separately and check whether independent allowed work continued. |

Cache the resolved model catalog with the client build, exact slug, effective effort and context limit. Save dated OpenAI release references separately from the local inventory and account availability. Record cached input from usage separately from fresh conversation state. The existing vendor index holds the dated desktop and CLI comparison. Its startup probe proves instruction assembly, while behavioral parity remains open until a saved Codex run completes the same episode and earns its receipt.

Standalone CLI `0.166.0` recheck on 2026-12-03: `codex debug models` listed `gpt-6.1-sol` (272,000, low), `gpt-6.1-terra` (500,000, low), and `gpt-6-luna` (272,000, medium). The values are catalog context and default effort. Neither 6.2 CTO slug appeared in this standalone catalog. Run its acceptance episode on a client that exposes the requested slug and pin medium effort for the CTO.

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
