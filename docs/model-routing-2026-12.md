# Model routing report · December 2026

Volatile cross-provider snapshot verified `2026-12-16` through `2026-12-23` against provider docs, Artificial Analysis
(AA v5.0.2 and v5.1), Vals AI, Arena, OpenRouter and OpenCode Go APIs. Use [model-routing.md](model-routing.md) for
authority, effort-flag translation and fallback rules; `local/Laima/setup.md` owns eligibility, spend and assignments.

**Headline:** Mid-effort frontier tiers routinely beat blind `max` (`gpt-6.3-astra` Medium matches `gpt-6.2-sol` Max in
a quarter of the time; `claude-opus-5-6` has a flat low-to-high curve—Low beats `claude-opus-5-5` Max at ~12% cost, and
High matches `gpt-6.3-astra` Max at 26% cost while burning 35–45% fewer output tokens than Opus 5.5 at Med–Xhigh;
`astra` High and `gemini-4-neon` High hold near-frontier quality well below `max` latency). Never rank by `AA / USD` or
`AA / min`—dividing an ordinal score by tiny costs hides quality floors. Subscription quotas and retry loops outweigh
API benchmark cost per task.

## Model catalog

Rates are Standard API USD per 1M tokens (input / output / cache read) before cliffs, cache-write charges or fast tiers.

| Provider | Model (`API ID`) | Context / Max out | Modalities | Efforts (default; traps) | Standard $/1M (In/Out/Cache) |
|---|---|---|---|---|---|
| OpenAI | GPT-6.3 Astra (`gpt-6.3-astra`) | 1.05M (922K in) / 128K | Text, image, audio, video (`video_read`) | `low`–`max`, `persistent` beta (no `none`) | $8 / $40 / $0.40 |
| OpenAI | GPT-6.2 Sol (`gpt-6.2-sol`) | 1.05M (922K in) / 128K | Text, image | `low`–`max` (rejects `none`) | $2 / $10 / $0.10 |
| OpenAI | GPT-6.1 Terra (`gpt-6.1-terra`) | 1.05M (922K in) / 128K | Text, image | `none`, `low`–`max` (`medium`; tools need Responses API) | $1 / $5 / $0.05 |
| OpenAI | GPT-6 Luna (`gpt-6-luna`) | 1.05M (922K in) / 128K | Text, image | `none`, `low`–`max` (`medium`; Chat tools need `none`) | $0.10 / $0.50 / $0.01 |
| Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | 1M / 128K | Text, image, PDF | `low`–`max` (`high`; adaptive thinking always on) | $8 / $40 / $0.20 |
| Anthropic | Claude Opus 5.6 (`claude-opus-5-6`) | 1M / 128K | Text, image, PDF | `low`–`max` (`medium` API/CC; Orca reports `high`; adaptive thinking always on) | $4 / $20 / $0.20 |
| Anthropic | Claude Sonnet 5.6 (`claude-sonnet-5-6`) | 1M / 128K | Text, image, PDF | `low`–`max` (`medium`; adaptive thinking always on) | $2 / $10 / $0.10 |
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
| Z.ai | GLM-5.3 (`glm-5.3`, open-weight, custom license) | 1M / 128K | Text only | `low`, `high`, `max` (`max`; forced reasoning; Coding Plan aliases `med`->`high`, `xhigh`->`max`) | $1.40 / $4.40 / $0.26 |
| Z.ai | GLM-5.4 (`glm-5.4`, open-weight, custom license) | 1M / 128K | Text, image, video, PDF (no video on OpenCode Go) | `low`, `high`, `max` (`max`; forced reasoning; Coding Plan aliases `med`->`high`, `xhigh`->`max`) | $1.40 / $4.40 / $0.26 |

## Comparison

### AA v5.0.2 by effort (`2026-12-16`)

Compare candidates at the **actual effort they will run**, not their peak row.

| Model | Efforts shown | AA v5.0.2 | USD / task | Minutes | Key takeaway |
|---|---|---|---:|---:|---|
| GPT-6.3 Astra | Med / High / xHigh / Max | 57 / 61 / 62 / 64 | $1.01 / $1.95 / $2.74 / $6.13 | 2.2 / 3.9 / 5.6 / 12.3 | High is 3.1x cheaper than Max; `persistent` (63, $18.53, 23.6m) is a trap |
| GPT-6.2 Sol | Med / High / xHigh / Max | 52 / 55 / 56 / 57 | $0.41 / $0.56 / $0.65 / $1.01 | 3.4 / 5.0 / 6.0 / 9.9 | Everyday coding sweet spot at Med/High; Fast 2x, Ultrafast 3x |
| GPT-6.1 Terra | High / Max | 43 / 51 | $0.26 / $0.96 | 4.5 / 16.1 | Fast visual/UI drafting at Low–High; Max is dominated by Sol Med (`2.3x` cost, `4.7x` slower) |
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

### AA v5.1 snapshot (`2026-12-18` .. `2026-12-23` — not comparable with v5.0.2)

AA v5.1 rebased scores (e.g. Neon xHigh reads `59` here vs `62` on v5.0.2). Compare rows only inside this table.

| Model and effort | AA v5.1 | TB 4.1 | FC 2.0 | Omniscience (Acc / Non-Halluc) | USD / task | Minutes (or tok/s) |
|---|---:|---:|---:|---|---:|---:|
| Claude Opus 5.6 (Max / Xhigh / High / Med / Low) | 64.8 / 62.0 / 61.2 / 58.9 / 58.7 | 73.2% / 68.7% / 67.7% / 66.2% / 64.6% | 50.9% / 53.2% / 53.2% / 52.9% / 54.3% | 76.2%/69.0% (Max), 74.9%/65.3% (High) | $11.37 / $3.35 / $2.12 / $1.58 / $1.42 | 26.0 / 8.8 / 5.8 / 4.6 / 4.2m (128 tok/s Max; 14.52s TTFAT High) |
| Claude Fable 5.2 (Max) | 61.6 | 61.6% | 48.8% | 79.1% / 40.7% | $32.63 | 50.6m (109.9 tok/s) |
| GPT-6.3 Astra (Max) | 61.5 | 66.2% | 48.4% | 65.4% / 36.0% | $8.06 | 16.0m (54.7 tok/s) |
| Claude Sonnet 5.6 (Max / Xhigh / High / Med / Low) | 59.1 / 57.4 / 54.2 / 49.1 / 45.9 | 62.6% / 61.6% / 57.1% / 52.0% / 46.0% | 48.9% / 51.1% / 52.4% / 48.2% / 44.6% | 71.6%/65.4% (Max), 70.6%/60.8% (High) | $7.82 / $2.80 / $1.40 / $0.73 / $0.55 | 21.7 / 10.1 / 5.8 / 3.4 / 2.6m (170 tok/s Max; 18.17s TTFAT High) |
| Gemini 4 Neon (xHigh / High / Med) | 59 / 57 / 51 | — / 63.6% / — | — / 43.3% / — | 59.4% / 86.1% (High) | $7.52 / $4.39 / $2.18 | 21.5 / 13.7 / 7.5m |
| GPT-6.3 Astra (High / Med) | 58 / 54 | — | — | — | $2.39 / $1.20 | 4.9 / 2.9m |
| Claude Opus 5.5 (Max / High / Med) | 55.1 / 47.6 / 44.7 | 59.1% / 56.1% / 53.0% | 46.9% / 35.9% / 33.1% | 64.8%/36.1% (High), 65.5%/49.7% (Max) | $12.22 / $4.17 / $2.91 | 108 tok/s (High) |
| Gemini Helium (xHigh / High / Med / Low / Min) | 55 / 50 / 40 / 25 / 21 | 58.1% (High) | 37.1% (High) | 53.8% / 84.2% (High) | $3.80 / $2.28 / $0.91 / $0.21 / $0.15 | 11.0 / 6.4 / 2.9 / 1.1 / 0.8m |
| GPT-6.2 Sol (High / Med) | 51 / 48 | — | — | — | $0.65 / $0.47 | 6.3 / 4.5m |
| Gemini 4 Hydrogen (xHigh / High / Med / Low) | 50 / 47 / 36 / 22 | — | — | — | $3.61 / $2.17 / $0.90 / $0.41 | 15.0 / 8.6 / 4.1 / 1.5m |
| DeepSeek V4.1 Flash 1214 (Max, DS API) | 38 | 53.0% | 28.4% | 38.8% / 35.8% | $0.97 | 16.8m (233 tok/s) |
| Muse Ember 1.1 (Max, Meta) | 37 | 54.0% | 29.7% | 25.0% / 75.8% | $0.0882 | 8.2m (245 tok/s) |
| Mistral 5 Flash (Max) | 37 | 44.4% | 24.9% | 36.7% / 54.9% | $0.99 | 9.8m |
| GLM-5.4 (Max / High / Low, Z.ai) | 37 / n/a / 27 | 46.5% / 37.4% / 33.8% | 28.2% / 24.3% / 16.2% | 26.0%/88.1% (Max), 35.1%/48.0% (High), 31.8%/46.1% (Low) | $6.62 / — / $3.47 | 14.5m / — / 9.2m (100.5 tok/s, 42.2s TTFAT Max) |
| GLM-5.3 (Max / Low, Z.ai) | n/a | 40.9% / 34.8% | 21.6% / 12.7% | 32.3% / 61.1% vs 31.9% / 36.8% | — | 95.9 / 82.0 tok/s |
| Muse Glimmer 1.5 (xHigh, 29.6B dense local) | 31 | 34.8% | 26.2% | 20.9% / 66.1% | Local | 74.5k out tok/task |
| Qwen4-35B-A3B (xHigh, 35B/3B MoE local) | 24 | 21.2% | 16.1% | 18.9% / 79.6% | Local | 279k out tok/task |

- **Opus 5.6 & Sonnet 5.6 vs 5.5 (`2026-12-21`):** Opus 5.6 cuts output tokens 35–45% at Med–Xhigh (`44.8K` vs `72.9K`
  at High; `71%` fewer input tokens), nearly doubles High non-hallucination (`36.1% -> 65.3%`; Max `49.7% -> 69.0%`),
  drops silently cheating on Anthropic's leaked-answer coding test (`17.3% -> 3.3%`; Sonnet `11.7% -> 3.3%`), and raises
  strict tools to `256` (from `20`). Regressions: AA-Briefcase v1.1 (`1758` vs `1789` Max) and GDPval-AA v2.1 (`1766`
  vs `1866` Max) trail Opus 5.5 Max, and `FC 2.0` peaks at Low (`54.3%`) rather than Max (`50.9%`). Sonnet 5.6 removes
  5.5's effort cliff (`+21.2` pts at Med: `27.9 -> 49.1`).
- **Claude 5.6 Arena & Vals AI (`2026-12-23`):** On Arena Agent Index, `Sonnet 5.6 (Max)` debuts at `#4` (`1,341`,
  `$2.86/task`, `9.6m`, Pareto frontier — behind `Fable 5.2 Max` `1,449` `#1`, `Astra Max` `1,395` `#2`, and `Opus 5.5
  Max` `1,388` `#3` on the same day); `Opus 5.6` is not yet in the top 15. Vals AI confirms a steep `max` cliff on both
  models: `Max` costs `2.5x–2.9x` `High` (`$27.30` vs `$10.98` Opus; `$17.87` vs `$6.10` Sonnet) with no overall Index
  gain and sharply more timeouts (e.g. Code Migration). On Vals RSI Index, `Opus 5.6`'s `#1` (`43.4%`) relies on
  imputing `Opus 5.5` for 2 refused AI-R&D tasks (`43.4% -> 18.5%` if scored zero); on TB 4.1, `Opus 5.6` triggered
  fallbacks on `26/198` runs (`3/3` LLM-training tasks blocked vs `0/3` on `Sonnet 5.6`; `-7.6 pts` TB 4.1, `-0.9 pts`
  overall Vals Index if scored failed) vs `12/198` on `Sonnet 5.6`.
- **Dominated traps (same provider & modalities; skip unless noted exception holds):** *v5.1:* `Fable 5.2 Max` (`9.7x`
  `Opus 5.6 Xhigh`, `-0.4 AA`), `Sonnet 5.6 Max` (`3.7x` `Opus 5.6 High`, `-2.1 AA`), `Sonnet 5.6 Xhigh` (`2.0x` `Opus
  5.6 Low`, `-1.3 AA`), `Opus 5.5 Max` (`8.6x` `Opus 5.6 Low`, `-3.6 AA`), `Opus 5.5 High/Med` (`5.3–5.7x` `Sonnet 5.6
  Med/Low`, `-1.2` to `-1.5 AA`), `Hydrogen Low` (`2.0x` `Helium Low`, `-3 AA`). *Exceptions:* 30-day Covered Model
  retention (`Opus 5.6`/`Fable 5.2`), `Claude 5.6` safeguards, Briefcase/GDPval regressions. *Max-step cliffs (v5.1):*
  `Opus 5.6 Xhigh->Max` `$2.86/pt`, `Sonnet 5.6 Xhigh->Max` `$2.95/pt`, `Astra High->Max` `$1.62/pt`, `Neon High->xHigh`
  `$1.57/pt`. *v5.0.2:* `Astra Persistent` (`3.0x` `Max`), `Fable xHigh` (`1.6x` `High`, `+0 AA`), `Carbon High` (`2.1x`
  `Neon High`, `+0 AA`), `Terra Max` (`2.3x` `Sol Med`, `4.7x` slower), `3.8 Flash High` (`3.8x` `Hydrogen Med`).
- **Helium vs peers:** Helium High matches Hydrogen xHigh (`50`) at 63% cost and 43% time (`253.5 tok/s`). Raise to
  `xhigh` only on a real `high` miss (`1.7x` cost, `166k` out tok/task for `+5` pts). Sol High (`51`) and Astra Medium
  (`54`) beat Helium High on pure AA $/task; Helium's edge is native audio/video/Office reach and Antigravity quota.
- **Mistral 5 Flash local OMP pilot (`2026-12-18`):** all 5 arms (`mistral-high/max`, `ember-high/xhigh`,
  `deepseek-high`) scored `18/18` on bounded tasks, but Mistral lagged sharply on multi-file edits (`726.5s` summed at
  `high` / `1,143.5s` at `max` vs `255.0s` `ember-high` and `207.9s` `deepseek-high`) at `3.1x`–`4.6x` Ember list cost.
- **GLM-5.4 vs GLM-5.3 & effort cliff (`2026-12-23`):** At `max`, `glm-5.4` beats `glm-5.3` on most shared AA v5.1
  evals (`TB 4.1` `46.5%` vs `40.9%`, `FC 2.0` `28.2%` vs `21.6%`, `Briefcase` `1652` vs `1491`, `HLE-Diamond` `36.9%`
  vs `17.9%`, `Omniscience` non-hallucination `88.1%` vs `61.1%`, net `+17.2` vs `+6.0`) and adds vision/PDF (`MMMU-Pro
  79.4%`), though factual accuracy drops (`32.3% -> 26.0%`) via stronger abstention. *Effort cliff:* dropping `glm-5.4`
  below `max` collapses non-hallucination (`88.1% -> 48.0%` at `high`, `46.1%` at `low`) and coding (`TB 4.1` `-9.1`
  pts at `high`, `-12.6` at `low`; `AA 27` at `low`)—run reviews/coding at `max` only (and avoid `glm-5.3` at `low`:
  `61.1% -> 36.8%` non-hallucination, `FC 2.0` `21.6% -> 12.7%`). *API cost & leaderboards:* `$0.26/M` cache reads push
  `glm-5.4` Max to `$6.62/task` (`$5.80` cache reads across `22.6M` input tokens), costing more than higher-scoring APIs
  (`Opus 5.6 High` `$2.12`, `Astra High` `$2.39`, `Helium High` `$2.28`, `Sol High` `$0.65`, `DeepSeek Flash Max`
  `$0.97`); on Vals Index (`56.09%`, `#28/41`, `$6.39`) and Arena Agent/Coding (`#34` `1,132` / `#35` `1,149`, off
  frontier), it trails `DeepSeek Flash` (`61.46%` Vals; `#30`/`#28` Arena) and `Mistral 5 Flash` (`60.25%` Vals;
  `#31`/`#30` Arena), and trailed `glm-5.3` on the earlier Dec 8 Vals Index (`56.17%` vs `58.40%`, `25%` cheaper) as
  well as Vals Legal/Finance (`74.71%`/`60.51%` vs `76.89%`/`61.41%`) while running faster.
- **GLM-5.4 / GLM-5.3 host variance (`2026-12-23`):** All 12 AA-tested `glm-5.4` hosts match reference accuracy
  (`97.7%–102.9%`), unlike `glm-5.3` (high-fidelity `0%`-error hosts: Nebius `99.3%`, Supernova `99.2%`, Modal `99.1%`,
  Z.ai `98.5%`, Fireworks standard `97.1%`; avoid Scaleway `67.2%`, LithosAI Ultra Chat `73.3%`, FriendliAI `76.6%`;
  watch Parasail `4.7%` errors). On `glm-5.4`, `Systalyze` (`394.9 tok/s`, `3.7m`, `0%` errors; not OpenRouter ZDR) and
  `Modal` (`357.0 tok/s`, `4.1m`, `0%` errors, OpenRouter ZDR) are `~3.5x–4x` faster than Z.ai (`100.5 tok/s`, `2.3%`
  errors), and `Mistral` (`$4.71/task`, `$0.18/M` cache read, OpenRouter ZDR) cuts cost `29%`; watch elevated errors on
  `Crusoe` (`4.0%`), `Multiverse` (`4.0%`, accuracy untested) and `Baseten` (`3.1%`).
- **Local hardware fit:** Glimmer 1.5 (29.6B dense) beats Qwen4-35B-A3B sharply on AA v5.1 (`31` vs `24`) with `3.7x`
  fewer output tokens, but decode collapses if weights spill to RAM: 4-bit (`15.7–16.4 GB`) needs `24 GB+` VRAM /
  `32 GB+` unified memory; on `16 GB` GPUs test 2/3-bit quants (`12.4–14.1 GB`) vs Qwen4 MoE (tolerates RAM spill).

## Role fit and gotchas

- **Frontier planning, hard debugging & cross-family review:** `gpt-6.3-astra` High/xHigh (fastest decision turnaround),
  `claude-opus-5-6` Med/High (strong default/fallback for ordinary engineering and source-code review; avoid blind
  `max`—`5.4x` High cost, `26.0m/task` and higher timeouts; switch to `claude-opus-5-5` for ZDR-strict API,
  `frontier_llm`/`cryptanalysis` fallbacks or Briefcase/GDPval-sensitive knowledge work, and to `gpt-6.3-astra` for
  recurring `cyber`/`bio` fallbacks since Opus 5.5 shares those blocks) / `claude-fable-5-2` High, `gemini-4-neon`
  High/xHigh (flat 1M native audio/video/Office + strong non-hallucination). Always pass `--effort` explicitly for Opus
  5.6 (API/Claude Code default `medium`, Orca reports `high`). Hold `gemini-helium`, `glm-5.4` and `glm-5.3` off open
  architecture, security-boundary planning and multi-wave orchestration when frontier routes are available.
- **Everyday scoped builds, investigation & research:** `gpt-6.2-sol` Med/High (cheapest high-scoring coding workhorse),
  `claude-sonnet-5-6` Med/High (explicit `--effort`; narrow targeted fallback, not a general replacement for Opus 5.6,
  Astra or Helium—`Xhigh`/`Max` are dominated by Opus 5.6 Low/High, and Vals AI flags weaker strict-rule checklists and
  screenshot bugs; fits non-Covered ZDR API lanes, free-tier/scoped work, or LLM/ML-training tasks where Opus 5.6 hits
  its pretraining classifier—unblocked, though training-time reductions limit pretraining/kernel knowledge, so compare
  with Opus 5.5 or another family), `gemini-helium` High (beats Hydrogen everywhere; strong recall/non-hallucination for
  research, media extraction and cross-family review of non-Gemini work), `claude-sonnet-5-5` at `xhigh`/`max` only
  (avoid below `xhigh`), `gpt-6.1-terra` Low–High for visual/UI drafting.
- **Bounded work, parallel sweeps & extraction:** `muse-ember-1.1` High/Max (lowest verified task cost, flat 1M
  multimodal; weak `25.0%` factual recall—back with objective checks or stronger verifier) and `deepseek-flash` High/Max
  (MIT open-weight, vision, off-peak half price; verify host fidelity—AA errors up to `31%`, low `35.8%`
  non-hallucination). `glm-5.4` Max replaces `glm-5.3` on Z.ai Coding Plan (`1.5x` larger quota; verify individual plan
  data terms before private code), direct API (ZDR by agreement) or OpenRouter ZDR hosts, and multimodal (image/PDF) or
  high-non-hallucination (`88.1%`) third-family code/security review—run at `max` only (see effort cliff above; watch
  "marathon thinking" loops and `$6.62/task` API cache-read cost vs cheaper higher-scoring peers). Keep `glm-5.3`
  (High/Max) for text-only bulk lanes on OpenCode Go, where `glm-5.4`'s lower denominator burns far faster (see
  Billing); reserve `opencode-go/glm-5.4` for short, low-cache multimodal or high-non-hallucination slices.
- **Triage & local privacy-first lanes:** `gpt-6-luna` / `claude-haiku-5-5` for cheap classification/triage.
  `Muse-Glimmer-1.5-30B` for local zero-marginal-cost coding/multimodal when VRAM fits; keep verification on tools and
  primary files (`20.9%` Omniscience accuracy).

## Billing and data terms

- **OpenAI:** `>272K` input doubles input/cache and multiplies output `1.5x` for the whole request. Cache writes cost
  `1.25x` (30m) or `2.5x` (12h Responses API). Fast is `2x`; Sol Ultrafast (`3x`) rises to `6x` on `2027-03-01`.
  Regional residency adds `10%`.
- **Anthropic:** Cache writes cost `1.25x` (5m) / `2x` (1h). `claude-haiku-5-5` jumps `5x` above `100K` prompt tokens.
  Claude 4.7+ tokenizer is ~30% denser. US-only adds `1.1x`. `claude-opus-5-6` and `claude-fable-5-2` are Covered Models
  requiring 30-day API retention by default unless Legacy ZDR exemption or EFS ZDR beta applies (`400` API / `403`
  Google-managed Vertex otherwise); `claude-opus-5-5` and `claude-sonnet-5-6` are not Covered Models (standard
  commercial ZDR remains available). Claude 5.6 (`claude-opus-5-6`, `claude-sonnet-5-6`) has an Oct 2026 knowledge
  cutoff (vs Jun 2026 on Fable 5.2 / Haiku 5.5), drops `output-300k-2026-03-24` (`128K` sync max output), and uses
  account-bound one-way thinking blocks (editing earlier turns returns `400` by default); Opus 5.6 fast mode (`$8/$40`,
  up to `2.5x`) is Google Cloud only at launch. *Safeguard fallbacks (automatic in first-party products, opt-in on API):*
  ordinary secure coding and source-code vulnerability discovery are allowed at GA (`<1%` defensive false positives);
  classifier triggers downgrade by domain—`cyber` (compiled-binary vuln discovery, exploit or defensive security outside
  Cyber Verification Program): `Opus 5.6 -> Opus 4.8` (steep regression), `Sonnet 5.6 -> Sonnet 5`; `frontier_llm`
  (pretraining research and nonstandard ML accelerator kernels; both models also had training-time reductions limiting
  pretraining/kernel knowledge): `Opus 5.6 -> Opus 5.5`, while `Sonnet 5.6` has no pretraining classifier (nonstandard
  kernels only `-> Sonnet 5`); `cryptanalysis` and adjacent theoretical math (number theory, complexity, quantum
  algorithms, and sometimes algebraic geometry/combinatorics; Vals also saw `coq-block-bound` `3/3` on Opus 5.6): `Opus
  5.6 -> Opus 5.5`, `Sonnet 5.6 -> Sonnet 5.5`; `bio` (dual-use chemistry/biology): `Opus 5.6 -> Opus 5`, `Sonnet 5.6
  -> Sonnet 5.5`.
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
- **Z.ai (`GLM-5.4` / `GLM-5.3`):** Direct API (`$1.40/$4.40/$0.26` for both; Singapore DPA, no Business API model
  training except abuse/safety/submitted feedback, ZDR by separate agreement) enforces reasoning (`low`/`high`/`max`;
  `clear_thinking: false` default on all endpoints starting with `glm-5.4`). *GLM Coding Plan* (`$18+/mo`): opposite of
  OpenCode Go—`glm-5.4` grants `1.5x` more quota than `glm-5.3` (`4.6/1.1/16` vs `6.9/1.7/24` multipliers; `0.5x`
  off-peak outside Mon–Fri `14:00–18:00 UTC+8`), and aliases `med->high`, `xhigh->max`, disabled `->low` (individual
  Coding Plan training/retention terms unconfirmed; check before private code). *OpenCode Go* (`1M` context / `131K` max
  output, EU/US ZDR `0` days retention, `training: false` for both): `opencode-go/glm-5.3` has a `$200/mo` base
  denominator (`$400` Go Plus, `$205` Go Teams) vs `opencode-go/glm-5.4`'s `$15/mo` (`$60` Go Plus, `$20` Go Teams—`13.3x`
  faster burn on base Go, `6.7x` Go Plus, `10.25x` Go Teams; no video input on Go). Both bill `$0.26/M` cached reads
  (`glm-5.3` burns `22x`–`43x` more Go allowance per cached token than DeepSeek Flash; `glm-5.4` burns `289x`–`578x`
  more, or `1.73%` of monthly base Go per 1M cached tokens)—avoid `>50`-turn cache-heavy loops on Go. *OpenRouter:*
  `z-ai/glm-5.4` has 10 verified ZDR endpoints (incl. `Mistral`/`Baseten` `$0.18/M` cache read, `Modal`, `Nebius`,
  `Bedrock`); `Z.AI` and `Alibaba` are non-ZDR. Keep private code off unverified `glm-5.3` OpenRouter FP4 endpoints.

*Scope note:* Snapshot covers published provider docs, AA v5.0.2/v5.1, Vals AI, Arena and OpenRouter/OpenCode Go
catalogs as of `2026-12-16`..`2026-12-23` (Claude 5.6 and GLM-5.4/5.3 benchmarks, OpenCode Go, Z.ai and OpenRouter terms
refreshed `2026-12-23`). Verify live account eligibility, active ZDR/telemetry settings and harness model catalogs
before dispatch.
