# Model routing report · December 2026

Volatile cross-provider snapshot verified `2026-12-16` through `2026-12-19` against provider docs, Artificial Analysis
(AA v5.0.2 and v5.1), Arena, OpenRouter and OpenCode Go APIs. Use [model-routing.md](model-routing.md) for authority,
effort-flag translation and fallback rules; `local/Laima/setup.md` owns eligibility, spend and assignments.

**Headline:** Mid-effort frontier tiers routinely beat blind `max` (`gpt-6.3-astra` Medium matches `gpt-6.2-sol` Max in
a quarter of the time; `astra` High and `gemini-4-neon` High hold near-frontier quality well below `max` latency). Never
rank by `AA / USD` or `AA / min`—dividing an ordinal score by tiny costs hides quality floors. Subscription quotas and
retry loops outweigh API benchmark cost per task.

## Model catalog

Rates are Standard API USD per 1M tokens (input / output / cache read) before cliffs, cache-write charges or fast tiers.

| Provider | Model (`API ID`) | Context / Max out | Modalities | Efforts (default; traps) | Standard $/1M (In/Out/Cache) |
|---|---|---|---|---|---|
| OpenAI | GPT-6.3 Astra (`gpt-6.3-astra`) | 1.05M (922K in) / 128K | Text, image, audio, video (`video_read`) | `low`–`max`, `persistent` beta (no `none`) | $8 / $40 / $0.40 |
| OpenAI | GPT-6.2 Sol (`gpt-6.2-sol`) | 1.05M (922K in) / 128K | Text, image | `low`–`max` (rejects `none`) | $2 / $10 / $0.10 |
| OpenAI | GPT-6.1 Terra (`gpt-6.1-terra`) | 1.05M (922K in) / 128K | Text, image | `none`, `low`–`max` (`medium`; tools need Responses API) | $1 / $5 / $0.05 |
| OpenAI | GPT-6 Luna (`gpt-6-luna`) | 1.05M (922K in) / 128K | Text, image | `none`, `low`–`max` (`medium`; Chat tools need `none`) | $0.10 / $0.50 / $0.01 |
| Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | 1M / 128K | Text, image, PDF | `low`–`max` (`high`; adaptive thinking always on) | $8 / $40 / $0.20 |
| Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | 1M / 128K | Text, image, PDF | `low`–`max` (`medium`; adaptive thinking always on) | $4 / $20 / $0.20 |
| Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | 1M / 128K | Text, image, PDF | `low`–`max` (`high`) | $2 / $10 / $0.10 |
| Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | 1M / 128K | Text, image, PDF | `low`–`max` (`medium`) | $0.10 / $0.50 / $0.01 (<=100K) |
| Google | Gemini 4 Carbon (`gemini-4-carbon`) | 1M shared / 64K sync (1M bg) | Text, image, audio, video, PDF/Office/ODF | `low`, `medium`, `high` (`medium`; no `xhigh`/`max`; `argon` routes here) | $4 / $20 / $0.20 |
| Google | Gemini 4 Neon (`gemini-4-neon`) | 1M shared / 64K sync (1M bg) | Text, image, audio, video, PDF/Office/ODF | `low`, `medium`, `high`, `xhigh` (`high`; no `max`) | $3 / $15 / $0.15 |
| Google | Gemini Helium (`gemini-helium`, succeeds Hydrogen) | 1M shared / 64K sync (512K in agy) | Text, image, audio, video, PDF/Office/ODF | `minimal` (API only), `low`–`xhigh` (`high`; OpenRouter defaults `medium`) | $1.50 / $7.50 / $0.075 |
| Google | Gemini 4 Hydrogen (`gemini-4-hydrogen`) | 1M shared / 64K sync (1M bg) | Text, image, audio, video, PDF/Office/ODF | `low`, `medium`, `high`, `xhigh` (`high`; no `max`) | $1.50 / $7.50 / $0.075 |
| Google | Gemini 3.8 Flash (`gemini-3.8-flash`) | 1M / 64K | Text, image, audio, video, PDF | `low`, `medium`, `high` (`medium`) | $0.75 / $3.75 / $0.075 (2x `2027-01-01`) |
| DeepSeek | DeepSeek-V4.1-Flash-1214 (`deepseek-flash`, MIT) | 1M / 384K | Text, image | `none`, `low`, `high` (default), `max` (`med`/`xhigh`->`high`, `min`->`low`) | $0.30 / $1.20 / $0.006 peak (0.5x off-peak) |
| Meta | Muse Ember 1.1 (`muse-ember-1.1`) | 1M / 524K | Text, image, audio, video, PDF | `minimal`–`max` (`max`) | $0.07 / $0.35 / $0.002 |
| Meta | Muse Spark 1.3 (`muse-spark-1.3`) | 1M | Text, image, audio, video, PDF | `minimal`–`max` (`high`) | $1.25 / $4.25 / $0.15 |
| Meta | Muse Wonder 1.0 (`muse-wonder-1.0`) | 1M | Text, image, audio, video, PDF | `minimal`–`max` (`max`; `Wonder Full` has no API ID) | $4 / $20 / $0.20 |
| Meta | Muse Glimmer 1.5 (`Muse-Glimmer-1.5-30B`, Apache 2.0) | 1M+ | Text, image, video | `low`, `medium`, `high`, `xhigh` (`xhigh`; local self-host) | Local ($0.30 / $1.20 / $0.04 OpenRouter) |
| Mistral | Mistral 5 Flash (`mistral-5-flash`, Public Preview) | 1M / 256K | Text, image | `low`, `high` (default), `max` (mandatory reasoning; no `none`/`med`/`xhigh`) | $0.21 / $0.60 / $0.025 |
| Z.ai | GLM-5.3 (`glm-5.3`, open-weight, custom license) | 1M / 128K (131K OpenCode Go) | Text only | `low`, `high`, `max` (`max`; forced reasoning; Coding Plan aliases `med`->`high`, `xhigh`->`max`) | $1.40 / $4.40 / $0.26 |
| Z.ai | GLM-5.4 (`glm-5.4`, proprietary) | 1M / 128K | Text, image, PDF | `low`, `high`, `max` (`max`; forced reasoning) | $1.40 / $4.40 / $0.26 |

## Comparison

### AA v5.0.2 by effort (`2026-12-16`)

Compare candidates at the **actual effort they will run**, not their peak row.

| Model | Efforts shown | AA v5.0.2 | USD / task | Minutes | Key takeaway |
|---|---|---|---:|---:|---|
| GPT-6.3 Astra | Med / High / xHigh / Max | 57 / 61 / 62 / 64 | $1.01 / $1.95 / $2.74 / $6.13 | 2.2 / 3.9 / 5.6 / 12.3 | High is 3.1x cheaper than Max; `persistent` (63, $18.53, 23.6m) is a trap |
| GPT-6.2 Sol | Med / High / xHigh / Max | 52 / 55 / 56 / 57 | $0.41 / $0.56 / $0.65 / $1.01 | 3.4 / 5.0 / 6.0 / 9.9 | Everyday coding sweet spot at Med/High; Fast 2x, Ultrafast 3x |
| GPT-6.1 Terra | High / Max | 43 / 51 | $0.26 / $0.96 | 4.5 / 16.1 | Fast visual/UI drafting at Low–High; Max trails Sol Max |
| GPT-6 Luna | Low / Max | 10 / 28 | $0.006 / $0.20 | 0.4 / 8.3 | Ultra-cheap routing/triage only |
| Claude Fable 5.2 | High / xHigh / Max | 62 / 62 / 65 | $9.08 / $14.83 / $26.54 | 15.3 / 24.9 / 42.0 | #1 Arena Agent/Coding (`1,433`/`1,472`); High gets most capability at ~1/3 Max |
| Claude Opus 5.5 | Med / High / xHigh / Max | 48 / 52 / 58 / 59 | $2.45 / $3.46 / $6.05 / $10.04 | 6.8 / 9.0 / 15.4 / 25.6 | #2 Arena (`1,361`/`1,396`); API defaults to Med (48); xHigh sits 1 pt under Max |
| Claude Sonnet 5.5 | Med / High / xHigh / Max | 31 / 41 / 50 / 55 | $0.78 / $1.64 / $4.09 / $10.02 | 3.5 / 6.5 / 14.1 / 32.0 | Steep quality cliff below `xhigh` (-14 pts at High, -24 at Med) |
| Claude Haiku 5.5 | Low / Med / High / Max | 19 / 25 / 30 / 37 | $0.12 / $0.34 / $0.66 / $1.87 | 2.1 / 3.9 / 6.2 / 14.9 | Steep cliff below Max; pair with objective checks |
| Gemini 4 Neon | Med / High / xHigh | 55 / 60 / 62 | $1.90 / $3.74 / $6.44 | 6.3 / 11.7 / 20.8 | #1 AutomationBench (`79.3%`), #2 Arena Outcome (`1,433`); High beats Carbon on cost/errors |
| Gemini 4 Carbon | High | 60 | $7.76 | 26.2 | High Omniscience non-hallucination (`88.6%`), but `9.4%` 5-day AA error rate |
| Gemini 4 Hydrogen | Med / High / xHigh | 41 / 51 / 54 | $0.80 / $1.87 / $3.16 | 3.5 / 7.3 / 12.9 | Superseded by Helium at identical rates |
| Gemini 3.8 Flash | High | 31 | $3.02 | 12.8 | Rarely beats Hydrogen/Helium; doubles `2027-01-01` |
| Muse Ember 1.1 | Max | 41 | $0.0773 | 10.1 | Lowest verified task cost (`TB 4.1 54.0%`, `AutoBench 71.6%`); weak factual recall |
| DeepSeek V4.1 Flash 1214 | Max (3rd-party / Official) | 41 | $0.32–$0.36 / $0.86 peak | 11.0 / 15.0 | `AutoBench 73.4%`, `TB 4.1 53.0%`; off-peak $0.43; 3rd-party host error rate up to `31%` |
| Mistral 5 Flash | Max (Mistral API) | 40 | $0.83 | 7.4 | `10.7x` Ember cost, weaker AA coding (`TB 4.1 44.4%`, `FC 2.0 24.9%`); no AA High row |
| Muse Wonder 1.0 | High / Max | 41 / 44 | n/a / $6.95 | n/a / 12.4 | Poor API value (`~57x` Ember token rates for +0–3 AA pts) |

### AA v5.1 snapshot (`2026-12-18` / `2026-12-19` — not comparable with v5.0.2)

AA v5.1 rebased scores (e.g. Neon xHigh reads `59` here vs `62` on v5.0.2). Compare rows only inside this table.

| Model and effort | AA v5.1 | TB 4.1 | FC 2.0 | Omniscience (Acc / Non-Halluc) | USD / task | Minutes (or tok/s) |
|---|---:|---:|---:|---|---:|---:|
| Gemini 4 Neon (xHigh / High / Med) | 59 / 57 / 51 | — / 63.6% / — | — / 43.3% / — | 59.4% / 86.1% (High) | $7.52 / $4.39 / $2.18 | 21.5 / 13.7 / 7.5m |
| GPT-6.3 Astra (High / Med) | 58 / 54 | — | — | — | $2.39 / $1.20 | 4.9 / 2.9m |
| Gemini Helium (xHigh / High / Med / Low / Min) | 55 / 50 / 40 / 25 / 21 | 58.1% (High) | 37.1% (High) | 53.8% / 84.2% (High) | $3.80 / $2.28 / $0.91 / $0.21 / $0.15 | 11.0 / 6.4 / 2.9 / 1.1 / 0.8m |
| GPT-6.2 Sol (High / Med) | 51 / 48 | — | — | — | $0.65 / $0.47 | 6.3 / 4.5m |
| Gemini 4 Hydrogen (xHigh / High / Med / Low) | 50 / 47 / 36 / 22 | — | — | — | $3.61 / $2.17 / $0.90 / $0.41 | 15.0 / 8.6 / 4.1 / 1.5m |
| Claude Opus 5.5 (High) | 48 | 56.1% | 35.9% | 64.8% / 36.1% | — | 108 tok/s |
| DeepSeek V4.1 Flash 1214 (Max, DS API) | 38 | 53.0% | 28.4% | 38.8% / 35.8% | $0.97 | 16.8m (233 tok/s) |
| Muse Ember 1.1 (Max, Meta) | 37 | 54.0% | 29.7% | 25.0% / 75.8% | $0.0882 | 8.2m (245 tok/s) |
| Mistral 5 Flash (Max) | 37 | 44.4% | 24.9% | 36.7% / 54.9% | $0.99 | 9.8m |
| GLM-5.4 (Max, Z.ai) | 37 | 46.5% | 28.2% | 26.0% / 88.1% | — | 95.5 tok/s |
| GLM-5.3 (Max / Low, Z.ai) | n/a | 40.9% / 34.8% | 21.6% / 12.7% | 32.3% / 61.1% vs 31.9% / 36.8% | — | 93.2 / 87.3 tok/s |
| Muse Glimmer 1.5 (xHigh, 29.6B dense local) | 31 | 34.8% | 26.2% | 20.9% / 66.1% | Local | 74.5k out tok/task |
| Qwen4-35B-A3B (xHigh, 35B/3B MoE local) | 24 | 21.2% | 16.1% | 18.9% / 79.6% | Local | 279k out tok/task |

- **Helium vs peers:** Helium High matches Hydrogen xHigh (`50`) at 63% cost and 43% time (`253.5 tok/s`). Raise to
  `xhigh` only on a real `high` miss (`1.7x` cost, `166k` out tok/task for `+5` pts). Sol High (`51`) and Astra Medium
  (`54`) beat Helium High on pure AA $/task; Helium's edge is native audio/video/Office reach and Antigravity quota.
- **Mistral 5 Flash local OMP pilot (`2026-12-18`):** all 5 arms (`mistral-high/max`, `ember-high/xhigh`,
  `deepseek-high`) scored `18/18` on bounded tasks, but Mistral lagged sharply on multi-file edits (`726.5s` summed at
  `high` / `1,143.5s` at `max` vs `255.0s` `ember-high` and `207.9s` `deepseek-high`) at `3.1x`–`4.6x` Ember list cost.
- **GLM-5.3 host variance & effort cliff:** Never run reviews/audits at `low` (non-hallucination drops `61.1% -> 36.8%`,
  `FC 2.0` `21.6% -> 12.7%`). High-fidelity hosts (`0%` AA errors): Nebius FP4 (`99.3%`), Supernova FP4 (`99.2%`),
  Modal (`99.1%`), Z.ai (`98.5%`), Fireworks (`97.1%`–`98.5%`). Avoid Scaleway (`67.2%`), LithosAI (`73.3%`), FriendliAI
  (`76.6%`) and Parasail (`21.2%` errors).
- **Local hardware fit:** Glimmer 1.5 (29.6B dense) beats Qwen4-35B-A3B sharply on AA v5.1 (`31` vs `24`) with `3.7x`
  fewer output tokens, but decode collapses if weights spill to RAM: 4-bit (`15.7–16.4 GB`) needs `24 GB+` VRAM /
  `32 GB+` unified memory; on `16 GB` GPUs test 2/3-bit quants (`12.4–14.1 GB`) vs Qwen4 MoE (tolerates RAM spill).

## Role fit and gotchas

- **Frontier planning, hard debugging & cross-family review:** `gpt-6.3-astra` High/xHigh (fastest decision turnaround),
  `claude-opus-5-5` xHigh / `claude-fable-5-2` High (strongest Arena coding/agent), `gemini-4-neon` High/xHigh (flat 1M
  native audio/video/Office + strong non-hallucination). Hold `gemini-helium` and `glm-5.3` off open architecture,
  security-boundary planning and multi-wave orchestration when frontier routes are available.
- **Everyday scoped builds, investigation & research:** `gpt-6.2-sol` Med/High (cheapest high-scoring coding workhorse),
  `gemini-helium` High (beats Hydrogen everywhere; strong recall/non-hallucination for research, media extraction and
  cross-family review of non-Gemini work), `claude-sonnet-5-5` at `xhigh`/`max` only (avoid below `xhigh`),
  `gpt-6.1-terra` Low–High for visual/UI drafting.
- **Bounded work, parallel sweeps & extraction:** `muse-ember-1.1` High/Max (lowest verified task cost, flat 1M
  multimodal; weak `25.0%` factual recall—back with objective checks or stronger verifier) and `deepseek-flash` High/Max
  (MIT open-weight, vision, off-peak half price; verify host fidelity—AA errors up to `31%`, low `35.8%`
  non-hallucination). `glm-5.3` High (raised Max) fits text-only cross-family code/security review and curated flat-rate
  ZDR lanes (OpenCode Go) where non-hallucination matters more than speed (`~2.5x` slower than Ember/DeepSeek).
- **Triage & local privacy-first lanes:** `gpt-6-luna` / `claude-haiku-5-5` for cheap classification/triage.
  `Muse-Glimmer-1.5-30B` for local zero-marginal-cost coding/multimodal when VRAM fits; keep verification on tools and
  primary files (`20.9%` Omniscience accuracy).

## Billing and data terms

- **OpenAI:** `>272K` input doubles input/cache and multiplies output `1.5x` for the whole request. Cache writes cost
  `1.25x` (30m) or `2.5x` (12h Responses API). Fast is `2x`; Sol Ultrafast (`3x`) rises to `6x` on `2027-03-01`.
  Regional residency adds `10%`.
- **Anthropic:** Cache writes cost `1.25x` (5m) / `2x` (1h). `claude-haiku-5-5` jumps `5x` above `100K` prompt tokens.
  Claude 4.7+ tokenizer is ~30% denser. US-only adds `1.1x`. `claude-fable-5-2` requires 30-day retention unless Legacy
  ZDR is authorized.
- **Google:** Flat 1M pricing on Carbon, Neon, Hydrogen and Helium (no explicit caching on Helium; no `eu`/DRZ on
  Helium Vertex; Antigravity caps Helium at 512K and shares Neon's quota bucket). Free API tier trains Google products
  (Paid does not). Scheduled: `gemini-3.8-flash` doubles `2027-01-01`; Gemini 4 cache writes cost `1.25x` starting
  `2027-01-12`. Individual Antigravity plans train by default unless **Telemetry** is toggled off in Settings (not ZDR
  even off; Team/Workspace disable training by default). Cursor/Grok Build bills Helium at list price outside included
  usage pools.
- **DeepSeek:** Peak Mon–Fri `01:00–04:00Z` & `06:00–10:00Z` (excluding Chinese public holidays); off-peak `0.5x`.
  Third-party hosts vary wildly in price, caching, retention and error rate (Bitdeer/Fireworks `$0.32–$0.36` vs Crusoe
  `$1.68` / `31%` errors).
- **Meta:** Standard API mode is flat 1M and no-training for Ember 1.1, Spark 1.3 and Wonder 1.0. Muse Code
  subscriptions default to training-eligible Contributor mode unless disabled. Local Glimmer 1.5 is Apache 2.0
  (OpenRouter hosted `$0.30/$1.20/$0.04` is `4.3x` Ember direct).
- **Mistral:** `mistral-5-flash` Public Preview is excluded from Mistral ZDR, and OpenRouter's contributor endpoint
  trains (`verifiedZdr: false` on both OpenRouter endpoints). Keep private repo/vault work off Public Preview until GA
  ZDR is verified. Multi-turn reasoning must replay `ThinkChunk`.
- **Z.ai (`GLM-5.3`):** Direct API (`$1.40/$4.40/$0.26`, Singapore DPA, no training, ZDR by separate agreement) enforces
  reasoning (`low`/`high`/`max`). OpenCode Go (`opencode-go/glm-5.3`) provides EU/US ZDR (`0` days retention) with a
  `$200/mo` base denominator (`13.3x` slower burn than `glm-5.4`'s `$15/mo`), **but** `$0.26/M` cached-read burns
  `22x`–`43x` more Go allowance per cached token than DeepSeek Flash—avoid `>50`-turn cache-heavy loops on Go. Keep
  private code off unverified OpenRouter FP4 endpoints.

*Scope note:* Snapshot covers published provider docs, AA v5.0.2/v5.1, Arena and OpenRouter/OpenCode Go catalogs as of
`2026-12-16`..`2026-12-19`. Verify live account eligibility, active ZDR/telemetry settings and harness model catalogs
before dispatch.
