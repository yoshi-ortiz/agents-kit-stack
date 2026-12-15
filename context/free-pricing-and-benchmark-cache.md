# Free Pricing and Benchmark Cache

Eliminating **waste** while driving **Goliath** burndown requires routing every session to the cheapest model tier (`small`, `mid`, `top`) that clears the quality bar without draining a subscription **tank**. This spec catalogs 100% free, zero-API-key primary sources for LLM pricing and independent benchmarks, a two-layer **kaizen** cache architecture for `cyber-skills`, and a subscription/quota-aware relative cost model for the LAB Director RL orchestrator.

## 1. Free Public Pricing & Spec JSON Registries (Zero-Auth)

All four registries below require no API key and return machine-readable JSON over HTTPS:

| Source | Endpoint / Package | License / Auth | Unit Scale | Key Fields |
| --- | --- | --- | --- | --- |
| **OpenRouter Models API** | `https://openrouter.ai/api/v1/models` | Public, zero-auth | **USD / 1 token** (multiply by `1e6`) | `data[].id`, `context_length`, `pricing.prompt`, `pricing.completion`, `pricing.image`, `pricing.request`, `architecture`, `top_provider` |
| **LiteLLM Price Registry** | `https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json` | MIT, zero-auth | **USD / 1 token** (multiply by `1e6`) | `input_cost_per_token`, `output_cost_per_token`, `cache_read_input_token_cost`, `cache_creation_input_token_cost`, `max_input_tokens`, `max_output_tokens`, `litellm_provider`, `mode` |
| **Pydantic `genai-prices`** | `https://raw.githubusercontent.com/pydantic/genai-prices/refs/heads/main/prices/new_data/v2/data.json` (`UpdatePrices` / `DEFAULT_UPDATE_URL`) | Open-source, zero-auth | **USD / 1M tokens** (via `calc_price`) | Historical pricing, context-length tiers, request tiers (`standard` vs `flex` / `priority`) |
| **Models.dev (`anomalyco/models.dev`)** | `https://models.dev/api.json` (`models.json`, `catalog.json`) | Open-source, zero-auth | **USD / 1M tokens** (do **not** multiply by `1e6`) | `cost.input`, `cost.output`, `cost.reasoning`, `cost.cache_read`, `cost.cache_write`, `cost.web_search`, `cost.tiers` |

> **Unit-Normalization Guardrail:** OpenRouter and LiteLLM report **per-token** USD strings/floats, whereas `models.dev` and `genai-prices` report **per-1M-token** USD. Normalizing every ingested row into USD per 1M tokens (`input_1m`, `output_1m`, `cache_read_1m`, `cache_write_1m`, `reasoning_1m`) prevents 1,000,000x cost miscalculations.

## 2. Official Publisher Pricing & Quota Pages

Official vendor pages remain the ground truth for new releases, cache multipliers, and batch/priority lanes, indexed under [vendors](../vendors/README.md):

| Vendor | Official Pricing URL | Key Pricing Modifiers |
| --- | --- | --- |
| **Anthropic** | `https://platform.claude.com/docs/en/about-claude/pricing` (`https://anthropic.com/pricing`) | Output typically 5x input; prompt caching write/read rates; Batch API (~50% discount); regional residency multipliers |
| **OpenAI** | `https://openai.com/api/pricing` | Tiered budget/flagship/reasoning rates; long-context threshold rows; prompt caching; Batch API; flex/priority tiers |
| **Google Gemini** | `https://ai.google.dev/gemini-api/docs/pricing` | Flash vs Pro lanes; Standard vs Priority inference; context caching; Batch API |

## 3. Free Independent Benchmark Sources

| Benchmark | Primary Free Access | Format | What It Measures |
| --- | --- | --- | --- |
| **SWE-bench** | `https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json` (`swe-bench/experiments` for raw `preds.json` / `results.json`; HF `SWE-bench/SWE-bench_Verified`) | Static JSON / HF Dataset | Real GitHub issue resolution (`resolved` %) across Verified, Lite, Test, Multimodal |
| **LiveCodeBench** | `github.com/LiveCodeBench/LiveCodeBench` & HF `livecodebench/code_generation` | HF Dataset / GitHub | Contamination-free competitive coding across versioned release windows |
| **LMArena / Chatbot Arena** | HF `lmarena-ai/leaderboard-dataset` (subsets: `text`, `vision`, `search`, `webdev`; splits: `latest`, `full`) & `mathewhe/chatbot-arena-elo` | HF Dataset (CSV/JSON export) | Human-preference Elo ratings across text, coding, vision, and search |
| **Epoch AI** | `https://epoch.ai/data/all_ai_models.csv` (`epoch.ai/benchmarks/use-this-data`, `pip install epochai`) | CC-BY CSV / Python | Training compute (FLOPs), release dates, parameters, and capability benchmarks |
| **Artificial Analysis** | Free read-only MCP server at `https://mcp.artificialanalysis.ai/mcp` (raw REST API/exports are paid) | MCP tool queries | Independent intelligence index, throughput (tok/s), latency, and blended $/1M |

## 4. Two-Layer Cache Architecture for `cyber-skills`

To avoid loading large raw JSON blobs into agent context (pure **waste**), split persistence into a local machine-readable cache and a committed `OKF v0.2` index:

1. **Layer 1 — Local Normalized JSON Cache (Gitignored: `.bigbang/cache/`):**
   - Files: `.bigbang/cache/prices.json`, `.bigbang/cache/benchmarks.json`, `.bigbang/cache/meta.json` (`fetched_at`, `etag`, `ttl_hours`).
   - Refresh policy: `24h` TTL for pricing (`genai-prices` / `models.dev` / `litellm` / `openrouter`), `7d` TTL for benchmarks (`swebench`, `lmarena`, `epoch.ai`, `livecodebench`). Conditional HTTP (`ETag` / `If-Modified-Since`) avoids redundant downloads.
   - Schema per model ID: `{provider, model_id, context_window, max_output, input_1m, output_1m, cache_read_1m, cache_write_1m, reasoning_1m, swe_verified, livecodebench, arena_elo, tier}`.
   - **Integration with [tokens.py](../skills/kit/bigbang/tokens.py):** `claude_usage()` reads `total_cost_usd` directly, whereas `codex_usage()` sets `cost_usd=None`. The RL orchestrator / tank runner computes `cost_usd` for Codex, Gemini, and Antigravity runs deterministically from `.bigbang/cache/prices.json`.
2. **Layer 2 — Committed `OKF v0.2` Distilled Tier Tables (`vendors/<vendor>/raw/*.okf.md`):**
   - Follows the `OKF v0.2` convention in [google/behaviors.md](../vendors/google/behaviors.md) with `stale_after` ISO-8601 timestamps in YAML frontmatter.
   - Holds only the compact routing summary (`small` / `mid` / `top` model IDs, blended $/1M, and benchmark tier) so agents read `< 30` lines on demand without touching raw JSON.

## 5. Subscription & Quota-Aware Relative Cost Model

Flat-rate subscriptions have **zero marginal USD** per token until a rolling window saturates. The LAB Director must normalize both **API USD cost** and **subscription tank burn** into a single routing cost:

### Subscription Quota Mechanics

| Ecosystem | Plans | 5-Hour Window | Weekly Window | Quota Unit & Sharing |
| --- | --- | --- | --- | --- |
| **Anthropic** | Pro (\$20) / Max (\$100, 5x) / Ultra (\$200) | Yes (5x Pro on Max) | Fixed weekly reset (5x Pro; top models capped ~50% of weekly) | Multiplier-based; shared across Claude Code, Desktop, and Web |
| **OpenAI** | Plus (\$20) / Pro (\$100–\$500) | Yes on Plus; **None** on Pro (\$100+) | Shared weekly token pool | Token-based, scaled by reasoning effort (`low`/`medium`/`high`/`xhigh`); shared across ChatGPT + Codex |
| **Google** | AI Pro (\$19.99) / Ultra (\$99.99–\$199.99) | Yes (5-hour refresh) | Rolling weekly cap (Ultra ~5x–20x Pro) | Workload-based pooling; model groups in Antigravity allow fallback across families |

### Normalized Routing Cost (`C_route`)

1. **API-Equivalent Baseline (`C_api`):**
   `C_api = (input * P_in + cache_read * P_cr + cache_write * P_cw + output * P_out + reasoning * P_r) / 1e6`
2. **Subscription Burn Weight (`w_sub`):**
   Normalize each model+effort against the provider's `mid` baseline (`w_sub = 1.0`): `small` chores (`0.1–0.25x`), `mid` SWE/CEO (`1.0x`), `top` CTO/reasoning (`3.0–5.0x`).
3. **Tank-Pressure Multiplier (`M_tank` from [tankgate.py](../skills/fix/scripts/tankgate.py)):**
   `tankgate.py` records `five` (5-hour %) and `week` (weekly %) in `~/.claude/tank.json` with thresholds `TANK_LEVELS=85,89,95` (`alert=85`, `careful=89`, `critical=95`):
   - `tank < 85%` (normal): `M_tank = 1.0`. Route by capability-per-dollar (`benchmark_score / C_api`) within the task's required tier (`small` / `mid` / `top`).
   - `85% <= tank < 89%` (`alert`): `M_tank = 1 / (1 - tank / 100)` (~6.7x–9.1x penalty on `top` tier). Downgrade non-CTO turns to `mid`/`small` or spill over to a cooler provider tank (e.g., Codex Pro or Antigravity).
   - `tank >= 89%` (`careful` / `critical`): `tankgate.py` refuses new sessions and subagents (`exit 2`). Finish the open ticket inline, save handoff, or route overflow to pay-as-you-go API using `C_api`.
