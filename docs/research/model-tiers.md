# Model tiers: ACP controls, pools and the tier list

Gathered 2026-11-21 on the R1–R4 machine (claude 2.1.330, codex-cli 0.147.0, grok 1.0.77, agy 1.5.14; claude-agent-acp 0.109.1, codex-acp 2.9.0). Re-audited 2026-11-23 with codex-cli 0.171.0, grok 1.0.92, agy 1.5.15, claude-agent-acp 0.110.0 and codex-acp 2.10.0 (each the latest per its vendor's release page): Codex now offers GPT-6.x, Grok gained an effort option, and the other lists and every earlier AA and Epoch score are unchanged. Re-audited 2026-11-24 with agy 1.5.16, which adds Gemini 4 Carbon (low–high) to the Gemini Models pool; Epoch's ECI now rates GPT-6.x and Carbon. Re-audited 2026-11-25 with opencode 2.4.1 (signed out), which adds the `opencode-go` lane; four of its models copy ratings made for the same models elsewhere. Re-audited 2026-12-18 (claude 2.1.352 with claude-agent-acp 0.117.1, codex-cli 0.174.0 with codex-acp 2.14.1, grok 1.0.106, agy 1.6.0, cursor-agent 2026.11.19, opencode 2.4.1): every score moved to AA v5.1, the list grew to five tiers, Gemini Helium replaced the deprecated Hydrogen, Codex lists GPT-6.3 Astra, Go serves GLM-5.4, MiniMax M4 and DeepSeek V4.1 Flash 1214, and Cursor's ACP offers only bracketed ids (§3). Re-checked 2026-12-20 against AA's Coding Agent Index (`artificialanalysis.ai/agents/coding-agents`), which moved tier 5's anchor to Fable `high` (replacing Carbon with Neon `xhigh` and raising Codex/Cursor to Astra `high`) and tuned `agy-gemini` tiers 2–3 to Helium `high`/`xhigh`. Re-audited 2026-12-21 after the Opus 5.6 and Sonnet 5.6 release (claude 2.1.354 with claude-agent-acp 0.118.1, agy 1.6.1, cursor-agent 2026.11.19): Claude's `opus`/`sonnet` aliases resolve to 5.6, tier 5 moves from `fable@high` to `opus@xhigh`, `agy-3p` moves to `claude-sonnet-5-6` / `claude-opus-5-6` (skipped until Antigravity offers them), and Cursor tier 3 moves to `claude-opus-5-6[context=300k,reasoning_effort=high,fast=false]@high`; non-Claude tiers stay on the 2026-12-20 bars. Re-checked 2026-12-24, when AA's Coding Agent Index rated both 5.6 models at every effort and Epoch rated both: the Claude tiers gain `sonnet@high` and drop `opus@max` (§3).

## 1. Probe

`T=<probe dir>/tiers`, `A=<probe dir>/adapters` (spec §19 setup), `S=docs/probes/config_probe.py`. The script sends `initialize` and `session/new {cwd, mcpServers: []}`, writes `configOptions`/`models`/`modes` to `$T/out/<label>.json`, sends `session/close` (all four advertise it, all answered ok), and terminates. It never sends `session/prompt`, so no inference ran. Cwd: a fresh `git init` dir `$T/run`.

```
CLAUDE_CODE_EXECUTABLE=$(command -v claude) python3 -I $S claude $T/run $T/out -- node $A/claude-acp/node_modules/@agentclientprotocol/claude-agent-acp/dist/index.js
CODEX_PATH=$(command -v codex) python3 -I $S codex $T/run $T/out -- node $A/codex-acp/node_modules/@agentclientprotocol/codex-acp/dist/index.js
python3 -I $S grok $T/run $T/out -- grok --no-auto-update agent stdio
AGY_CLI_DISABLE_AUTO_UPDATE=true python3 -I $S agy $T/run $T/out -- agy acp
```

### claude (claude-agent-acp 0.118.1, user's claude 2.1.354, probed 2026-12-21)

| id | category | values (current first) |
|---|---|---|
| `model` | `model` | current `opus`; `default` (Sonnet 5.6), `opus` (Opus 5.6), `fable` (Fable 5.2), `sonnet` (Sonnet 5.6), `haiku` (Haiku 5.5), `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-fable-5-1`, `claude-haiku-4-5-20251001`, `claude-sonnet-5`, `claude-opus-5`, `claude-fable-5`, `claude-opus-4-8`, `claude-opus-4-7`, `claude-opus-4-6` |
| `effort` | `thought_level` | current `medium`; `default`, `low`, `medium`, `high`, `xhigh`, `max` |
| `ultracode` | `model_config` | current `off`; `on`, `off` |
| `mode` | `mode` | current `auto`; `default`, `acceptEdits`, `plan`, `auto`, `bypassPermissions` |
| `agent` | none | current `default`; `default` plus the user's own subagent names |

- Effort is a separate `thought_level` option. Its values are the current model's `supportedEffortLevels` from the SDK, so the list changes when the model changes (`dist/session-effort.js:82–121`).
- Anthropic's effort doc says Opus 5.6, Sonnet 5.6, Fable 5.2 and Haiku 5.5 each support all five levels. Haiku 4.5 is not on its effort list, and Opus 4.6 lacks `xhigh` (platform.claude.com/docs/en/build-with-claude/effort).
- The current models are offered only as the aliases `haiku`, `sonnet`, `opus` and `fable`, so the list uses those. No pinned id for them is listed.
- No `models` field (the unstable API) is returned.

### codex (codex-acp 2.10.0, user's codex 0.171.0; probed on a Free-plan ChatGPT account, R13)

| id | category | values |
|---|---|---|
| `model` | `model` | current `gpt-6-luna`; `gpt-6-luna` ("Fast and affordable model for easier tasks"), `gpt-5.6-terra` ("Legacy balanced model for agentic coding"), `gpt-5.6-luna` ("Legacy fast model for simpler tasks") |
| `reasoning_effort` | `thought_level` | current `medium`; `low`, `medium`, `high`, `xhigh`, `max` |
| `mode` | `mode` | current `agent`; `read-only`, `workspace-write`, `agent`, `agent-full-access` |
| `collaboration_mode` | `collaboration_mode` | current `default`; `default`, `plan` |

- Effort has two forms: the separate `thought_level` option, and model-id suffixes in `models.availableModels` (`gpt-6-luna[low]` … `[max]`, current `gpt-6-luna[medium]`). Only `gpt-5.6-terra` adds `ultra`.
- The official model list (learn.chatgpt.com/docs/models, read 2026-11-23) names the Codex ids `gpt-6.2-astra`, `gpt-6-astra`, `gpt-6.2-sol`, `gpt-6.1-sol`, `gpt-6.1-terra` and `gpt-6-luna`, Astra and Sol "on supported plans"; codex 0.171.0's release notes add GPT-6.2 Sol and Astra. GPT-5.6 is not on it. The Free plan offers only `gpt-6-luna` of these. The page gives no per-model effort set; the list assumes `low`–`max` for each, as probed for Luna.
- The list never uses `ultra`: it delegates the work, so it is not an effort level.

### grok (`grok --no-auto-update agent stdio` 1.0.92; probed on a Free-tier account, R14)

| id | category | values |
|---|---|---|
| `model` | `model` | current `grok-4.7`; `grok-4.7` |
| `reasoning_effort` | `thought_level` | current `high`; `xhigh`, `high`, `medium`, `low` |

- 1.0.77 had no effort configOption; it showed effort only in `models.availableModels[grok-4.7]._meta`. 1.0.92 adds `reasoning_effort`.
- The documented route is the launch overlay `GROK_CONFIG='{"models":{"default":"grok-4.7","default_reasoning_effort":"<effort>"}}'` (`~/.grok/docs/user-guide/05-configuration.md:30–33`; `models.*` is on its allowlist). schmear sets model and effort this way at launch; the live tiers test confirmed it (spec R41).

### opencode (`opencode acp` 2.4.1, signed out with a placeholder `OPENCODE_API_KEY`; spec R46)

Same `initialize` and `session/new`, then `session/set_config_option` `model` per model; no `session/close`, no prompt. The Zen provider is denied through `OPENCODE_CONFIG_CONTENT` (spec §8.5), so every model is `opencode-go/<id>`.

| id | category | values |
|---|---|---|
| `model` | `model` | `<provider>/<model>`, here `opencode-go/*` |
| `effort` | `thought_level` | the model's variants plus `default`; absent for a model without variants |
| `mode` | `mode` | `build`, `plan` |

- Probed effort values: `opencode-go/gpt-6-luna` and `opencode-go/claude-haiku-5-5` `none`, `low`, `medium`, `high`, `xhigh`, `max`, `default`; `opencode-go/grok-4.7` `low`, `medium`, `high`, `xhigh`, `default`.
- Variants come from models.dev's per-model reasoning efforts (`packages/core/src/variant.ts:25–37` in anomalyco/opencode), so they differ by model; probed for the open-weight models: deepseek-v4-pro `high`, `max`; deepseek-v4.1-flash, glm-5.3, glm-5.3-flash and kimi-k3.1-pro `low`, `high`, `max`; kimi-k3 `max`; qwen4-max `none`, `low`, `high`, `xhigh`; qwen3.8-max and qwen3.8-flash `none`, `low`, `medium`, `xhigh`; qwen3.7-plus `none`, `high`, `max`; kimi-k2.7-code no `effort` option (each also offers `default`; `docs/probes/opencode_efforts.py`).
- An entry's `model` is the full `opencode-go/<id>` value and its `effort` is the `effort` value; the model list is the signed-in catalog's, so a model absent from it fails before the prompt.

### agy (`agy acp` 1.6.1, probed 2026-12-21)

| id | category | values |
|---|---|---|
| `model` | `model` | current `gemini-4-neon`; `gemini-4-neon`, `gemini-4-carbon`, `gemini-helium`, `gemini-4-hydrogen` (deprecated), `gemini-pro-orchestrator-neon`, `gemini-pro-orchestrator` (Carbon), `claude-opus-5-5`, `claude-sonnet-5-5` (5.6 not yet offered) |
| `thought_level` | `thought_level` | current `high`; `low`, `medium`, `high`, `xhigh` ("Extra") |
| `mode` | `mode` | current `default`; `default`, `accept-edits`, `auto`, `plan` |

- Effort has two forms: the `thought_level` option, and suffixed ids in `models.availableModels` (current `gemini-4-neon-high`).
- The suffixes give each model's real effort set:

  | Model | Efforts |
  |---|---|
  | Neon, Helium | low–xhigh |
  | Carbon | low–high |
  | Claude Opus 5.5, Claude Sonnet 5.5 | low–high |
  | Orchestrators | no effort variant |

- An entry's `model` is the configOption value, and its `effort` is the `thought_level` value.

## 2. Quota pools

| Agent | Model | Pool and windows |
|---|---|---|
| claude | every model | `claude`: `five_hour` + `seven_day` (spec §8.1) |
| claude | `sonnet` | + `seven_day_sonnet` |
| claude | `opus` | + `seven_day_opus` |
| claude | `fable` | + its `limits[].weekly_scoped` row ([CodexBar `docs/claude.md`](https://github.com/steipete/CodexBar/blob/e6edfb87d5bcdcd942de8b11d111d6c132ee392e/docs/claude.md) lines 254, 267 name Fable) |
| claude | `haiku` | main windows only (no Haiku-scoped window is documented) |
| codex | terra, luna | `codex`: one 43200-min window on the probed Free plan (R13) |
| grok | grok-4.7 | `grok`: weekly `currentPeriod` (R14) |
| agy | neon, carbon, helium, orchestrators | `Gemini Models` (weekly + 5h), per its member list in 1.6.0. |
| agy | claude-opus-5-5, claude-sonnet-5-5 (5.6 pending) | `Claude and GPT models` (weekly + 5h in 1.6.1; default tiers target `claude-opus-5-6`, `claude-sonnet-5-6`) |
| opencode | every `opencode-go/*` model | `opencode-go`: rolling 5 h, weekly and monthly meters of one shared allowance (spec §8.5) |

Group names come from `AGY_CLI_DISABLE_AUTO_UPDATE=true agy -p /usage --output-format json` (`status SUCCESS`, `num_turns 0`). It printed groups `Gemini Models` [weekly, 5h] and `Claude and GPT models` [weekly, 5h disabled]. Gemini 4 Argon is deprecated and not listed.

Because pools differ inside agy, the list keys agy by its spec §8.4 lanes: `agy-gemini` and `agy-3p`.

## 3. Tier list

**Reference scores.** Artificial Analysis Intelligence Index v5.1 per effort, from artificialanalysis.ai/models/<model>, and Epoch ECI with its 90% interval, from epoch.ai/data/eci_scores.csv (non-Claude models read 2026-12-18; Opus 5.6 and Sonnet 5.6 read 2026-12-24). Non-Claude lanes keep the 2026-12-18 bar values (22, 28, 45, 48, 58; ECI lows 158.23, 163.55, 165.52, 165.52, 169.33 from Haiku 5.5, Sonnet 5.5, Opus 5.5 and Fable 5.2) (§5):

| Tier | Claude entry | low | medium | high | xhigh | max | ECI (interval) | Held bar (2026-12-18) |
|---|---|---|---|---|---|---|---|---|
| 1 | Sonnet 5.6 @medium | 46 | 49 | 54 | 57 | 59 | 168.94 (165.36–172.79) | 22 (Haiku 5.5 @medium) |
| 2 | Sonnet 5.6 @high | as tier 1 | | | | | | 28 (Sonnet 5.5 @medium) |
| 3 | Opus 5.6 @medium | 59 | 59 | 61 | 62 | 65 | 174.7 (169.98–180.18) | 45 (Opus 5.5 @medium) |
| 4 | Opus 5.6 @high | as tier 3 | | | | | | 48 (Opus 5.5 @high) |
| 5 | Opus 5.6 @xhigh | as tier 3 | | | | | | 58 (Fable 5.2 @high) |

**Claude efforts.** AA per effort, read 2026-12-24 (Intelligence Index v5.1.1; Coding Agent Index v2.1 in Claude Code). Costs are API prices per task:

| Entry | Tier | Index | Cost | CAI | Cost | Time |
|---|---|---|---|---|---|---|
| Sonnet low | — | 46 | $0.56 | 48.5 | $0.51 | 13 min |
| Sonnet medium | 1 | 49 | $0.74 | 50.2 | $0.66 | 15 min |
| Sonnet high | 2 | 54 | $1.42 | 53.6 | $1.00 | 18 min |
| Sonnet xhigh | — | 57 | $2.84 | 57.2 | $1.68 | 24 min |
| Sonnet max | — | 59 | $7.96 | 57.3 | $3.93 | 42 min |
| Opus low | — | 59 | $1.44 | 57.5 | $1.56 | 13 min |
| Opus medium | 3 | 59 | $1.62 | 57.6 | $1.64 | 15 min |
| Opus high | 4 | 61 | $2.20 | 58.7 | $2.07 | 18 min |
| Opus xhigh | 5 | 62 | $3.48 | 59.7 | $3.11 | 24 min |
| Opus max | — | 65 | $11.54 | 59.8 | $10.92 | 65 min |

Opus `max` adds 0.1 CAI over `xhigh` at 3.5× the cost, and Sonnet `xhigh` is no better than Opus `medium` at the same cost, so neither is in a tier.

**Rule.** `docs/probes/grid.py` computes the list. One rule applies to non-Claude lanes against the held 2026-12-18 bars, with owner overrides:
- **2026-12-20** (AA Coding Agent Index effort scaling): `agy-gemini` steps `gemini-helium@high` at tier 2 (+13.1 CAI over `medium`), `gemini-helium@xhigh` at tier 3 (50.1% CAI, outcoding `neon@medium` at half its token price), and `gemini-4-neon@high` at tier 4 (55.2% CAI). With tier 5's bar at 58, the rule picks `gpt-6.3-astra@high` (58; `xhigh` adds +0.0 CAI for 1.56× cost), `gemini-4-neon@xhigh` (59; 58.6% CAI, dominating `carbon@high` on score, cost and speed), and Cursor's `gpt-6.3-astra@high` (58).
- **2026-12-21** (Opus 5.6 & Sonnet 5.6 release): keep non-Claude tiers on the 2026-12-20 bars; set the Claude tiers by owner ruling to `sonnet@medium` (49), `opus@medium` (59), `opus@high` (61), `opus@xhigh` (62) and `opus@max` (65), dropping Haiku and Fable; swap `agy-3p` to `claude-sonnet-5-6` (tiers 1–2) and `claude-opus-5-6` (tiers 3–4, capped at `high` so absent from tier 5); and swap Cursor tier 3 directly to `claude-opus-5-6[context=300k,reasoning_effort=high,fast=false]@high` (Cursor's only Opus 5.6 ACP id fixes `reasoning_effort=high`).
- **2026-12-24** (AA Coding Agent Index rates 5.6): the Claude tiers become `sonnet@medium`, `sonnet@high`, `opus@medium`, `opus@high`, `opus@xhigh`, and `agy-3p` tier 2 becomes `claude-sonnet-5-6@high`.

1. Per lane, tier T holds the weakest offered `model@effort`, effort ≥ `medium`, whose AA score is at least the tier-T anchor's (22, 28, 45, 48, 58). A tie goes to the lower effort.
2. The chosen effort is never below `medium`. When the model lacks `medium`, it clamps to the model's highest effort, and only if that still meets the score.
3. When an effort has no AA score, it takes the nearest lower measured score. With no lower measured score, that effort is unrated.
4. When Epoch rates the model, the top of its ECI interval must reach the bottom of the anchor's interval (158.23, 163.55, 165.52, 165.52, 169.33); below it, the model is significantly weaker on Epoch and fails the tier. A model Epoch does not rate is judged on AA alone. ECI has one score per model, not per effort.

| Model | AA v5.1 scores | ECI (interval) | Rating |
|---|---|---|---|
| sonnet, opus | above | above | Claude tiers 1–5 (`sonnet@medium`, `sonnet@high`, `opus@medium`, `opus@high`, `opus@xhigh`). `haiku` (5.5: low 17, medium 22, high 26, xhigh 31, max 34; ECI 160.25, 158.23–162.55) and `fable` (5.2, `high` 58) are in no Claude tier. |
| gpt-6-luna | low 9, medium 16, high 19, xhigh 21, max 24 | 156.74 (154.92–158.75) | `max` at tier 1 (24 ≥ 22; ECI top 158.75 ≥ 158.23). |
| gpt-6.1-terra | low 25, medium 34, high 38, xhigh 41, max 47 | 167.06 (164.38–170.05) | `medium` at tier 2 (34 ≥ 28); `max` at tier 3 (47 ≥ 45). Paid plans. |
| gpt-6.2-sol | low 36, medium 48, high 51, xhigh 52, max 54 | 168.53 (165.66–171.72) | `medium` at tier 4 (48 ≥ 48). Max 54 misses tier 5 (58). |
| gpt-6.3-astra | low 39, medium 54, high 58, xhigh 59, max 61 | 174.7 (171.04–178.85) | `high` at tier 5 (58 ≥ 58; CAI 53.6% at $2.15, where `xhigh` adds +0.0 CAI at 1.56× cost). Released 2026-12-11; Codex lists it "if it appears in your model picker". |
| gpt-6.2-astra, gpt-6.1-sol, gpt-6-astra, gpt-6-sol | unscored (AA: deprecated) | listed | Excluded: no AA score. |
| grok-4.7 | low 28, high 33, xhigh 34; medium assumed 28 | 156.57 (154.76–158.54) | `medium` at tier 1 only: ECI top 158.54 is under Sonnet's 163.55. |
| gemini-helium | low 25, medium 40, high 50, xhigh 55 | not listed | `medium` at tier 1 (40 ≥ 22). Owner ruling: `high` at tier 2 (CAI 46.9% vs 33.8% at `medium`), `xhigh` at tier 3 (CAI 50.1%, outcoding `neon@medium`). Agy's key mode does not offer it. |
| gemini-4-neon | low 39, medium 51, high 57, xhigh 59 | 170.46 (167.55–173.8) | Owner ruling: `high` at tier 4 (57 ≥ 48; CAI 55.2% at $4.10). Rule: `xhigh` at tier 5 (59 ≥ 58; CAI 58.6% at $6.86, +3.5 CAI over `high`). |
| gemini-4-carbon | low 50, medium 53, high 55 | 169.05 (166.2–172.18) | Excluded by tier 5 bar (high 55 < 58); strictly dominated by Neon `xhigh` on AA, ECI, CAI (55.5% vs 58.6%), cost ($9.75 vs $6.86) and speed. |
| gemini-4-hydrogen | low 22, medium 36, high 47, xhigh 50 | 165.85 (163.38–168.66) | Excluded: deprecated, succeeded by Helium. |
| gemini-4-argon | unscored | 166.47 | Excluded: no AA score; offered only in key mode and on Go. |
| claude-opus-5-6, claude-sonnet-5-6 via agy | Assumption: the native scores | above | Owner ruling: Sonnet `medium` at tier 1 and `high` at tier 2, Opus `medium` at tier 3 and `high` at tier 4; capped at `high` by agy's suffix list, so none reaches tier 5. Not yet offered in `agy 1.6.1`, so `agy-3p` is skipped as not offered until Antigravity adds 5.6. |
| claude-haiku-5-5, gpt-6-luna, grok-4.7 via `opencode-go` | Assumption: the native scores | as native | Tier 1, at the efforts of their native rows (Haiku `medium`, Luna `max`, Grok `medium`). |
| deepseek-v4.1-flash via `opencode-go` | Go's 1214 build (models.dev, released 2026-12-14): high 36, max 38; low unscored | not listed | `high` at tiers 1–2 (36 ≥ 28, AA alone). Max 38 misses tier 3. |
| kimi-k3.1-pro via `opencode-go` | max 43 (AA's FAQ names the effort) | 161.1 (158.98–163.5) | `max` at tier 1. ECI top 163.5 is under Sonnet's 163.55. |
| glm-5.4 via `opencode-go` | low 27, max 37; high unscored, so 27 | 157.17 (155.07–159.43) | `high` at tier 1 (27 ≥ 22; ECI top 159.43 ≥ 158.23). Not tier 2: ECI. |
| minimax-m4 via `opencode-go` | low 37, max 43; medium–xhigh unscored, so 37 | not listed | `medium` at tiers 1–2 (37 ≥ 28, AA alone). |
| glm-5.3, deepseek-v4-pro, kimi-k3 via `opencode-go` | unscored on v5.1 (glm-5.3, kimi-k3: AA deprecated) | listed | Excluded: no AA score. |
| qwen4-max, glm-5.3-flash via `opencode-go` | one unlabeled score each: 39, 26 | 159.89; 153.66 | Excluded: AA does not name the effort (rule 3). |
| other `opencode-go` models (Qwen 3.x, MiniMax M3, MiMo, Hy, Step, LongCat, Muse, `*-contributor`, `*-free`) | not rated | — | Excluded: unrated, or train on your data, or carry no allowance. |
| cursor ids (`cursor-agent acp` 2026.11.19, probed 2026-12-21) | The native row's score at the effort fixed in the id. | as native | One id per model, its effort fixed: tier 1 Haiku 5.5 `high` (26), tier 2 GPT-6.1 Terra `medium` (34), tier 3 Opus 5.6 `high` (61; owner override replacing Opus 5.5 `medium`, since Cursor fixes Opus 5.6 at `reasoning_effort=high`), tier 4 Helium `high` (50), tier 5 GPT-6.3 Astra `high` (58). Fable is excluded: Cursor marks it NO ZDR. |
| composer-2.5, orchestrators | no score | no score | Excluded: unrated. |

Entries are `lane:model@effort`, using the provider's own values; a `cursor` entry's model is the full ACP id, whose bracket fixes the effort. `claude-credits` mirrors `claude`; `gemini-credits` runs at `high` (key mode offers `low` and `high` only, and does not offer Helium in agy 1.6.0, so tiers 1–2 stay `gemini-helium@high` and tiers 3–5 use `gemini-4-neon@high`). `opencode-go` lists every Go model that clears a tier rather than only the weakest, after `agy-3p`, ordered by the model's Go monthly limit, largest first (deepseek-v4.1-flash $100, kimi-k3.1-pro $60, the rest $15; `GET https://opencode.ai/inference/go/v1/models` `go.monthly_usage`, read 2026-12-18), since the router takes the first entry of a tier in list order (spec §9.2).

| tier | entries |
|---|---|
| 1 | `claude:sonnet@medium`, `codex:gpt-6-luna@max`, `grok:grok-4.7@medium`, `agy-gemini:gemini-helium@medium`, `agy-3p:claude-sonnet-5-6@medium`, `opencode-go:opencode-go/deepseek-v4.1-flash@high`, `opencode-go:opencode-go/kimi-k3.1-pro@max`, `opencode-go:opencode-go/glm-5.4@high`, `opencode-go:opencode-go/minimax-m4@medium`, `opencode-go:opencode-go/claude-haiku-5-5@medium`, `opencode-go:opencode-go/gpt-6-luna@max`, `opencode-go:opencode-go/grok-4.7@medium`, `cursor:claude-haiku-5-5[thinking=true,context=300k,reasoning_effort=high]@high`, `claude-credits:sonnet@medium`, `gemini-credits:gemini-helium@high` |
| 2 | `claude:sonnet@high`, `codex:gpt-6.1-terra@medium`, `agy-gemini:gemini-helium@high`, `agy-3p:claude-sonnet-5-6@high`, `opencode-go:opencode-go/deepseek-v4.1-flash@high`, `opencode-go:opencode-go/minimax-m4@medium`, `cursor:gpt-6.1-terra[context=272k,reasoning=medium,fast=false]@medium`, `claude-credits:sonnet@high`, `gemini-credits:gemini-helium@high` |
| 3 | `claude:opus@medium`, `codex:gpt-6.1-terra@max`, `agy-gemini:gemini-helium@xhigh`, `agy-3p:claude-opus-5-6@medium`, `cursor:claude-opus-5-6[context=300k,reasoning_effort=high,fast=false]@high`, `claude-credits:opus@medium`, `gemini-credits:gemini-4-neon@high` |
| 4 | `claude:opus@high`, `codex:gpt-6.2-sol@medium`, `agy-gemini:gemini-4-neon@high`, `agy-3p:claude-opus-5-6@high`, `cursor:gemini-helium[context=300k,reasoning_effort=high]@high`, `claude-credits:opus@high`, `gemini-credits:gemini-4-neon@high` |
| 5 | `claude:opus@xhigh`, `codex:gpt-6.3-astra@high`, `agy-gemini:gemini-4-neon@xhigh`, `cursor:gpt-6.3-astra[context=272k,reasoning=high,fast=false]@high`, `claude-credits:opus@xhigh`, `gemini-credits:gemini-4-neon@high` |

## 4. List as data

The default list is `DEFAULT_TIERS` in `src/tiers.ts`, printed in `docs/guide.md`.

## 5. Main unresolved uncertainty

Non-Claude tiers remain on the 2026-12-20 bars although Epoch ECI and AA's Coding Agent Index now rate Opus 5.6 and Sonnet 5.6: anchored to the 5.6 entries (49, 54, 59, 61, 62), Grok and every OpenCode Go model would clear no tier. Whether to re-anchor is an owner decision. Also, `agy-3p`'s `claude-sonnet-5-6` / `claude-opus-5-6` entries are skipped as not offered until Antigravity adds 5.6 (1.6.1 still offers 5.5 only). Several non-Claude entries clear their bar by a hair, on an aggregate index rather than a coding benchmark: GPT-6.2 Sol `medium` and GPT-6.3 Astra `high` tie their bars, GPT-6 Luna `max` clears Haiku by 2 and its ECI interval by 0.5, and Helium, MiniMax M4 and DeepSeek V4.1 Flash 1214 are judged on AA alone. Rule 1 routes to exactly these marginal entries. The GPT-6.1+ entries rest on the official Codex model list rather than a probe: the probed account offers only `gpt-6-luna` and `gpt-5.6-luna`, so it serves tier 1 only. The `opencode-go` entries assume Go serves each model at the quality its AA page measured, and Go's catalog was read signed out; no prompt has run on it. The `cursor` ids carry context and speed flags Cursor may change without notice; a changed id is dropped as not offered.
