# Model routing report · December 2026

Volatile cross-provider snapshot verified `2026-12-16` through `2026-12-26` against official provider docs, public
catalogs, Artificial Analysis (**AA v5.1.1**), Vals AI (v2.3), official Terminal-Bench 4.1 (`tbench.ai`), OpenRouter,
OpenCode Go, `models.dev` and secondary reports where primary pages were gated (marked below). Use
[model-routing.md](model-routing.md) for authority, effort-flag translation and fallback rules; `local/Laima/setup.md`
owns eligibility, spend and assignments.

**Headline:** Mid-effort frontier tiers routinely beat blind `max` (`claude-opus-5-6` has a flat low-to-high curve—Low
beats `claude-opus-5-5` Max at ~12% cost, High matches `gpt-6.3-astra` Max at 25% cost while burning 35–45% fewer
output tokens than Opus 5.5 at Med–Xhigh, and both `Opus 5.6` and `Sonnet 5.6` peak *below* `max` on `FrontierCode-AA
2.0` and Vals Index; `gpt-6.3-astra` High and `gemini-4-neon` High hold near-frontier quality well below `max`
latency, while `Astra` hallucinates more as effort rises). Never rank by `AA / USD` or `AA / min`—dividing an ordinal
score by tiny costs hides quality floors, and Science + Briefcase drive ~70–78% of AA's composite `$/task`. Subscription
quotas, cache reads/writes (often `60%–90%` of agentic API spend on cache-heavy models) and host cache-hit rates
outweigh headline output token prices.

## Model catalog

Rates are Standard API USD per 1M tokens (input / output / cache read) before long-context cliffs, explicit cache-write
surcharges or fast tiers.

| Provider | Model (`API ID`) | Context / Max out | Modalities (In) | Efforts (default; traps) | Standard $/1M (In/Out/Cache) |
|---|---|---|---|---|---|
| OpenAI | GPT-6.3 Astra (`gpt-6.3-astra`) | 1.05M (922K in) / 128K | Text, image, audio, video (`video_read`), PDF | `low`–`max`, `persistent` beta (no `none`; no Ultrafast) | $8 / $40 / $0.40 |
| OpenAI | GPT-6.2 Sol (`gpt-6.2-sol`) | 1.05M (922K in) / 128K | Text, image | `low`–`max` (rejects `none`) | $2 / $10 / $0.10 |
| OpenAI | GPT-6.1 Terra (`gpt-6.1-terra`) | 1.05M (922K in) / 128K | Text, image | `none`, `low`–`max` (`medium`; tools need Responses API) | $1 / $5 / $0.05 |
| OpenAI | GPT-6 Luna (`gpt-6-luna`) | 1.05M (922K in) / 128K | Text, image | `none`, `low`–`max` (`medium`; Chat tools need `none`) | $0.10 / $0.50 / $0.01 |
| Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | 1M / 128K | Text, image, PDF | `low`–`max` (`high`; adaptive thinking always on) | $8 / $40 / $0.20 |
| Anthropic | Claude Opus 5.6 (`claude-opus-5-6`) | 1M / 128K | Text, image, PDF | `low`–`max` (`medium` API/CC; Orca reports `high`; adaptive thinking always on) | $4 / $20 / $0.20 |
| Anthropic | Claude Sonnet 5.6 (`claude-sonnet-5-6`) | 1M / 128K | Text, image, PDF | `low`–`max` (`medium`; adaptive thinking always on) | $2 / $10 / $0.10 |
| Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | 1M / 128K | Text, image, PDF | `low`–`max` (`medium`; adaptive thinking always on) | $4 / $20 / $0.20 |
| Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | 1M / 128K | Text, image, PDF | `low`–`max` (`high`) | $2 / $10 / $0.10 |
| Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | 1M / 128K | Text, image, PDF | `low`–`max` (`medium`) | $0.10 / $0.50 / $0.01 (`<=100K`) |
| Google | Gemini 4 Carbon (`gemini-4-carbon`) | 1M shared / 64K sync (1M bg) | Text, image, audio, video, PDF/Office/ODF | `low`, `medium`, `high` (`medium`; no `xhigh`/`max`; `argon` routes here) | $4 / $20 / $0.20 |
| Google | Gemini 4 Neon (`gemini-4-neon`) | 1M shared / 64K sync (1M bg) | Text, image, audio, video, PDF/Office/ODF | `low`, `medium`, `high`, `xhigh` (`high`; no `max`) | $3 / $15 / $0.15 |
| Google | Gemini Helium (`gemini-helium`, succeeds Hydrogen) | 1M shared / 64K sync (512K in agy) | Text, image, audio, video, PDF/Office/ODF | `minimal` (API only), `low`–`xhigh` (`high`; OpenRouter defaults `medium`) | $1.50 / $7.50 / $0.075 |
| Google | Gemini 4 Hydrogen (`gemini-4-hydrogen`) | 1M shared / 64K sync (1M bg) | Text, image, audio, video, PDF/Office/ODF | `low`, `medium`, `high`, `xhigh` (`high`; no `max`) | $1.50 / $7.50 / $0.075 |
| Google | Gemini 3.8 Flash (`gemini-3.8-flash`) | 1M / 64K | Text, image, audio, video, PDF | `low`, `medium`, `high` (`medium`) | $0.75 / $3.75 / $0.075 (`2x` `2027-01-01`) |
| Meta | Muse Ember 1.1 (`muse-ember-1.1`) | 1M / 524K (270K Go) | Text, image, audio, video, PDF | `minimal`–`max` (`max`) | $0.07 / $0.35 / $0.002 |
| Meta | Muse Spark 1.3 (`muse-spark-1.3`) | 1M | Text, image, audio, video, PDF | `minimal`–`max` (`high`) | $1.25 / $4.25 / $0.15 |
| Meta | Muse Wonder 1.0 (`muse-wonder-1.0`) | 1M | Text, image, audio, video, PDF | `minimal`–`max` (`max`; `Wonder Full` has no API ID) | $4 / $20 / $0.20 |
| Meta | Muse Glimmer 1.5 (`Muse-Glimmer-1.5-30B`, Apache 2.0) | 1M+ | Text, image, video | `low`, `medium`, `high`, `xhigh` (`xhigh`; local self-host) | Local ($0.30 / $1.20 / $0.04 OpenRouter) |
| Moonshot | Kimi K3.1 Pro (`kimi-k3.1-pro`, open-weight custom, `2.8T/104B`) | 1M / 1M (944K OR) | Text, image, video | `low`, `high`, `max` (`max`; Go disables temp/`top_p`) | $2 / $10 / $0.20 (High Speed `2x`) |
| Moonshot | Kimi K3.2 Flash (`kimi-k3.2-flash`, closed at launch) | 1M / 1M (944K OR) | Text, image, video | `low`, `high`, `max` (`high`; Go disables temp/`top_p`; direct API not GA) | $0.30 / $1.20 / $0.006 (CW disputed; see Billing) |
| MiniMax | MiniMax M4 (`MiniMax-M4`; Go `minimax-m4`, weights unposted) | 1M / 262K (524K OR) | Text, image, video | `low`–`max` (`max`; severe cliff below `max`) | $0.80 / $3.10 / $0.05 (Highspeed `2x`) |
| InclusionAI | Ling 3.3 Flash (AA slug `ling-3-3-flash`, MIT, `560B/25B`, `2026-12-25`) | 1M | Text, image, video | Single default evaluated on AA | Pending on AA / major routers |
| DeepSeek | DeepSeek-V4.1-Flash-1214 (`deepseek-flash`, MIT, `552B/16B`) | 1M / 384K | Text, image | `none`, `low`, `high` (default), `max` (`med`/`xhigh`->`high`, `min`->`low`) | $0.30 / $1.20 / $0.006 peak (`0.5x` off-peak) |
| Alibaba | Qwen4 Max (`qwen4-max`, closed) | 1M / 262K (131K OR) | Text, image, video, PDF (no PDF Go/OR) | `low`, `high`, `xhigh` | $1.50 / $4.50 / $0.075 Intl ($1.425 / $4.275 OR) |
| Alibaba | Qwen4-35B-A3B (`qwen4-35b-a3b`, Apache 2.0, `35B/3B` MoE) | 1M / 262K | Text, image, video | `low`–`xhigh` (`xhigh`; local self-host) | Local ($0.06 / $0.36 / $0.003 DashScope) |
| Subquadratic | SubQ Savant 1.5 (`subq-savant-1.5`, closed beta) | 4.19M / 4.19M (32K OR; 128K IDEs) | Text, image, PDF | `low`, `high`, `max` (`high`; temp disabled) | $0.10 / $0.50 / $0.01 ($0.05 / $0.25 OR) |
| Z.ai | GLM-5.4 (`glm-5.4`, open-weight custom, `754B/40B`) | 1M / 128K | Text, image, video, PDF (no video Go) | `low`, `high`, `max` (`max`; forced reasoning; Coding Plan aliases `med`->`high`, `xhigh`->`max`) | $1.40 / $4.40 / $0.26 |
| Z.ai | GLM-5.3 (`glm-5.3`, open-weight custom, `753B/40B`) | 1M / 128K | Text only | `low`, `high`, `max` (`max`; forced reasoning; same Coding Plan aliases) | $1.40 / $4.40 / $0.26 |
| Mistral | Mistral 5 Flash (`mistral-5-flash`, open-weight `422B/24B`, Preview) | 1M / 256K | Text, image | `low`, `high` (default), `max` (mandatory reasoning; no `none`/`med`/`xhigh`) | $0.21 / $0.60 / $0.025 (Nano `95B/7B` `0.5x`) |
| StepFun | Step 5 (`step-5`, hosted API `600B/27B`) | 1M / 64K | Text, image, video | `low`–`max` | $1 / $2.70 / $0.10 |
| Amazon | Amazon Ergo (`amazon-ergo-1.0` / OR `amazon/ergo-1.0`, open-weight custom, `1.1T/55B`) | 1M | Text only | Single default evaluated on AA | $1 / $3 / $0.03 |
| xAI | Grok 4.7 (`grok-4.7`, closed) | 500K / 500K (450K OR) | Text, image, PDF (no PDF Go) | `low`, `medium`, `high` (default), `xhigh` | $2 / $6 / $0.50 (`>200K` `2x`; Priority `2x`) |

## Comparison

### AA v5.1.1 snapshot by effort (`2026-12-26`)

Compare candidates at the **actual effort they will run**, not their peak row. This unified **AA v5.1.1** table
supersedes the earlier v5.0.2 and v5.1 tables (v5.0.2 scores are not comparable with v5.1.1).

- **AA v5.1.1 composition (`4 × 25%`, verified `2026-12-26`):** Knowledge Work (`AA-Briefcase v1.1` 15%,
  `AutomationBench-AA v1.5` 5%, `GDP.pdf v1.1` 5%), Coding (`FrontierCode-AA 2.0` [`FC 2.0` — Cognition's 132-task
  maintainer PR-mergeability eval, **not** Function Calling] 15%, `Terminal-Bench 4.1` [`TB 4.1`] 10%), Science
  (`Terminal-Bench-Science 0.1` 15%, `FrontierPhysics` 10%), General (`AA-Omniscience v1.1` 10% accuracy + 5%
  non-hallucination, `HLE-Diamond` 10%). v5.1 → v5.1.1 (`2026-12-23`) moved `TB 4.1` and `TB-Science 0.1` to
  `mini-swe-agent 3.1.0` with 90%-window compaction (notably lifting `DeepSeek V4.1 Flash Max` `+1.57` AA / `+2.6 pp`
  TB 4.1) and credited 20-hour tool-cutoff progress on `FrontierPhysics`.
- **Index blind spots:** Science + Briefcase drive ~70–78% of composite `$/task` (Coding is only 20–27%); `GPT-6/5.6
  Luna` grades 45% of index weight; AA mixes eval token counts with live typical cache-hit rates; Claude 5.x runs carry
  `(Default Fallback)`; text-only models take a structural penalty on `HLE-Diamond`'s 272 image items; and `GDPval-AA
  v2.1`, `AA-LCR v1.1`, `τ²/τ³`, `LiveCodeBench`, `MMLU-Pro`, and `SciCode` (flagged `underReview` for dataset errors)
  are deprecated on AA.

| Model and effort | AA v5.1.1 | TB 4.1 | FC 2.0 (PR) | Omniscience (Acc / Non-Halluc) | USD / task | Minutes (`tok/s` · `TTFAT`) |
|---|---:|---:|---:|---|---:|---|
| Claude Opus 5.6 (Max / xHigh / High / Med / Low) | 65.2 / 62.1 / 61.2 / 58.9 / 58.7 | 73.7 / 68.7 / 67.7 / 66.2 / 64.6% | 50.9 / 53.2 / 53.2 / 52.9 / **54.3%** | 76.2%/69.0% (Max), 74.9%/65.3% (High), 74.2%/64.8% (Med) | $11.54 / $3.48 / $2.20 / $1.62 / $1.44 | 26.5 / 9.3 / 6.1 / 4.7 / 4.4m (`122–125` · `14.4s` High / `146s` Max) |
| Claude Fable 5.2 (Max / xHigh / High / Med) | 61.9 / 59.0 / 58.1 / 53.6 | 62.1 / 62.1 / 60.1 / 55.6% | 48.8 / 47.6 / 49.1 / 41.3% | **79.1%**/40.7% (Max), 77.2%/42.0% (High) | $32.67 / $18.22 / $11.00 / $4.57 | 51.6 / 30.5 / 18.8 / 8.7m (`108` · `23.5s` High / `248s` Max) |
| GPT-6.3 Astra (Max / xHigh / High / Med / Low) | 61.5 / 58.9 / 57.6 / 53.7 / 38.6 | 66.2 / 66.7 / 64.1 / 60.6 / 48.5% | 48.4 / 44.6 / 45.0 / 44.8 / 23.3% | 65.4%/**36.0%** (Max), 62.8%/47.0% (High), 60.4%/**50.0%** (Med) | $8.71 / $3.38 / $2.39 / $1.20 / $0.41 | 18.5 / 8.8 / 5.6 / 3.3 / 1.4m (`47–51` · `14.7s` High / `176s` Max); `persistent` 60.8, `$30.53`, 33.5m |
| Gemini 4 Neon (xHigh / High / Med / Low) | 59.4 / 56.8 / 50.5 / 38.8 | 65.2 / 63.6 / 55.1 / 32.8% | 44.4 / 43.3 / 36.9 / 26.9% | 60.5%/85.6% (xHigh), 59.4%/**86.1%** (High), 57.9%/83.8% (Med) | $7.54 / $4.36 / $2.18 / $1.02 | 20.8 / 13.7 / 7.7 / 3.5m (`125–127` · `27.6s` High / `55.7s` xHigh) |
| Claude Sonnet 5.6 (Max / xHigh / High / Med / Low) | 59.3 / 57.4 / 54.3 / 49.1 / 45.9 | 62.6 / 61.6 / 57.1 / 52.0 / 46.0% | 48.9 / 51.1 / **52.4%** / 48.2 / 44.6% | 71.6%/65.4% (Max), 70.6%/60.8% (High), 69.7%/57.3% (Med) | $7.96 / $2.84 / $1.42 / $0.74 / $0.56 | 21.9 / 10.3 / 5.9 / 3.4 / 2.6m (`160–170` · `17.1s` High / `128s` Max) |
| Gemini 4 Carbon (High / Med / Low) | 55.3 / 53.5 / 50.3 | 66.7 / 61.6 / 62.1% | 40.6 / 39.5 / 29.6% | 58.3%/88.6% (High), 48.9%/**95.8%** (Med) | $8.75 / $7.45 / $8.05 | 28.6 / 22.5 / 20.1m (`78` · `68.1s` High) |
| Gemini Helium (xHigh / High / Med / Low / Min) | 55.3 / 50.1 / 39.9 / 25.1 / 20.9 | 62.1 / 58.6 / 39.4 / 9.6 / 7.1% | 40.2 / 37.1 / 23.8 / 9.6 / 6.1% | 55.9%/81.9% (xHigh), 53.8%/**84.2%** (High), 48.7%/**40.8%** (Min) | $3.80 / $2.25 / $0.91 / $0.21 / $0.15 | 12.1 / 7.4 / 3.3 / 1.2 / 0.9m (`218–229` · `16.1s` High / `28.1s` xHigh) |
| Claude Opus 5.5 (Max / xHigh / High / Med / Low) | 55.1 / 53.6 / 47.6 / 44.7 / 31.8 | 59.1 / 59.6 / 56.1 / 53.0 / 31.3% | 46.9 / 44.2 / 35.9 / 33.1 / 15.8% | 65.5%/49.7% (Max), 64.8%/36.1% (High) | $12.22 / $7.40 / $4.17 / $2.91 / $1.16 | 27.9 / 18.3 / 10.5 / 7.8 / 3.5m (`114–120` tok/s) |
| GPT-6.2 Sol (Max / xHigh / High / Med / Low) | 53.8 / 51.8 / 51.1 / 47.9 / 35.9 | 60.1 / 55.1 / 58.1 / 53.5 / 37.9% | 44.4 / 42.8 / 40.2 / 41.4 / 31.4% | 61.6%/44.6% (Max), 61.4%/40.0% (High), 59.2%/38.9% (Med) | $1.14 / $0.73 / $0.65 / $0.47 / $0.22 | 11.5 / 7.0 / 5.9 / 4.3 / 2.1m (`66` · `2.9s` Med / `92.9s` Max) |
| Claude Sonnet 5.5 (Max / xHigh / High / Med) | 52.2 / 46.4 / 37.7 / 27.9 | 66.2 / 56.6 / 43.9 / 30.3% | 41.9 / 35.6 / 25.5 / 11.0% | 51.5%/56.7% (Max), 50.3%/36.4% (High) | $12.24 / $4.94 / $1.98 / $0.94 | 37.8 / 17.6 / 8.6 / 4.6m (`154` Max) |
| Gemini 4 Hydrogen (xHigh / High / Med / Low) | 50.9 / 47.3 / 36.4 / 22.0 | 56.1 / 56.1 / 28.8 / 6.6% | 39.0 / 36.3 / 31.5 / 9.3% | 50.5%/91.5% (xHigh), 48.2%/91.3% (High) | $3.74 / $2.19 / $0.95 / $0.41 | 14.1 / 8.5 / 3.9 / 1.4m (superseded by Helium) |
| GPT-6.1 Terra (Max / xHigh / High / Med / Low) | 47.1 / 41.1 / 37.9 / 33.7 / 25.0 | 56.6 / 46.5 / 42.9 / 31.8 / 15.2% | 42.1 / 36.9 / 37.5 / 34.5 / 24.5% | 47.6%/65.5% (Max), 47.3%/63.0% (High), 40.7%/**22.9%** (non-reas) | $1.08 / $0.46 / $0.31 / $0.20 / $0.08 | 17.0 / 8.0 / 5.5 / 3.6 / 1.6m |
| Muse Wonder Full / Wonder 1.0 (Max / High) | 46.5 / 40.3 / 36.7 | 55.6 / 53.5 / 39.4% | 37.8 / 27.9 / 26.6% | 41.0%/82.4% (Full), 38.0%/79.1% (Max) | n/a / $8.32 / $5.64 | n/a / 11.3 / 8.0m (`172` · `15.1s` Max) |
| Kimi K3.2 Flash (Max) | **43.7** | 58.6% | 30.3% | 35.8% / 69.2% (`+16.0`) | $1.64 (`$1.01` CW) | Speed/time pending on AA |
| MiniMax M4 (Max / Low) | 43.4 / 37.8 | 58.6 / 52.5% (`41.9–48.5%` med–xhigh) | 32.9 / 22.4% | 41.0%/58.4% (Max), **39.2–40.4%** (med–xhigh), **33.1%** (Low) | $1.80 / $1.19 | 34.2 / 24.6m (`88.6` · `119.0s` Max) |
| Kimi K3.1 Pro (Max) | 43.2 | **69.2%** | **25.5%** | 48.9% / 62.7% (`+29.9`) | $4.55 (`$2.70` CR) | 40.7m (**`32.7` · `163.8s`** 1P; AA `high` unverified) |
| Ling 3.3 Flash (MIT, `2026-12-25`) | 41.1 | 61.1% | 23.9% | 34.0% / 79.2% | Pending | Pending on AA |
| DeepSeek V4.1 Flash 1214 (Max / High, DS 1P peak) | 39.6 / 37.4 | 55.6 / 54.5% | 28.4 / 26.9% | 38.8%/**35.8%** (Max), 37.8%/40.3% (High) | $1.17 / $1.14 (`0.5x` off-peak) | 22.9 / 23.7m (`213` · `31.3s` Max) |
| Qwen4 Max (xHigh) | 39.4 | 49.5% | 26.5% | 43.7% / 71.6% (`+27.7`) | $3.65 (`$1.87` CW) | 24.5m (`81.2` · `68.0s`) |
| SubQ Savant 1.5 (Max, 4.19M ctx) | 37.5 | 47.0% | 31.9% | 39.8% / 36.2% | $0.92 (`71.2M` in tok) | 31.3m (`147` · `69.4s`) |
| Muse Ember 1.1 (Max / xHigh / High, Meta) | 37.4 / 35.7 / 33.8 | **54.0** / 45.5 / 41.9% | 29.7 / 27.0 / 25.9% | **25.0%**/75.8% (Max), 24.7%/78.3% (High) | **$0.093 / $0.080 / $0.066** | 6.8 / 5.9 / 5.0m (`281–292` · `13.8s` Max) |
| GLM-5.4 (Max / High / Low, Z.ai) | 37.2 / n/a / 26.6 | 46.5 / 37.4 / 33.8% | 28.2 / 24.3 / 16.2% | 26.0%/**88.1%** (Max), 35.1%/**48.0%** (High), 31.8%/**46.1%** (Low) | $6.57 (`$5.75` CR) / — / $3.43 | 15.8 / — / 10.4m (`91.5` · `35.4s` Max) |
| Mistral 5 Flash (Max) / Nano (Max) | 36.7 / 33.5 | 44.4 / 33.8% | 24.9 / 28.2% | 36.7%/54.9% (Flash), 19.7%/82.4% (Nano) | $0.97 / $0.57 | 14.6 / 7.8m (`154` / `291` · `48.2s` / `26.7s`) |
| Step 5 | 36.6 | 45.5% | 25.1% | **50.1%** / 63.9% (`+32.1`) | $1.90 (`$1.31` CR) | 6.4m (`164` · `24.6s`) |
| Amazon Ergo (text-only) | 35.1 | 50.0% | 28.8% | 34.0% / 77.4% | $2.15 | 9.9m (`330` · `16.7s`) |
| Grok 4.7 (xHigh / High / Low) | 34.4 / 33.7 / 27.9 | **25.3** / 25.8 / 16.2% | 28.9 / 27.5 / 21.8% | 42.7%/80.0% (xHigh), 45.7%/66.2% (Low) | **$16.07** / $13.13 / $4.38 | 32.6 / 25.2 / 13.2m (`64.5` · `71.6s`) |
| Claude Haiku 5.5 (Max / xHigh / High / Med / Low) | 34.2 / 31.2 / 26.3 / 22.1 / 17.2 | 34.3 / 28.8 / 22.7 / 15.2 / —% | 34.9 / 29.9 / 23.2 / 16.1 / —% | 34.7%/65.8% (Max), 31.7%/59.6% (Med) | $2.28 / $1.33 / $0.84 / $0.46 / $0.18 | 18.2 / 11.3 / 8.0 / 5.3 / 3.0m (`257` · `177s` Max) |
| Tencent Hy4 (High) | 32.2 | 37.9% | 31.2% | 50.0% / **10.9%** | $1.19 | 15.1m (`94.5` · `62.4s`) |
| Muse Glimmer 1.5 (xHigh, 30B dense local) | 31.0 | 34.8% | 26.2% | 20.9% / 66.1% | Local ($2.77 OR) | 11.3m (`74.5K` out tok/task; `89.8s` TTFAT) |
| GPT-6 Luna (Max / xHigh / High / Med / Low) | 24.4 / 20.6 / 18.8 / 16.3 / 8.9 | 12.6 / 8.1 / 5.1 / 2.5 / 0.0% | 25.2 / 18.4 / 18.6 / 12.8 / 2.2% | 39.6%/**20.7%** (Max), 36.1%/**15.2%** (Low) | $0.27 / $0.16 / $0.11 / $0.05 / $0.005 | 10.9 / 6.6 / 5.4 / 3.3 / 0.5m |
| Qwen4-35B-A3B (xHigh, 35B/3B MoE local) | 24.0 | 21.7% (`11.1%` high) | 16.1% | 18.9% / 79.6% (`49.4%` non-reas) | Local ($0.69 API) | 49.2m (`278K` out tok/task) |
| Partial / legacy (no composite v5.1.1): `GLM-5.3` Max/Low; `3.8 Flash` High; `DS V4 Pro` Max | — | `40.9/34.8%`; `18.2%`; `14.1%` | `21.6/12.7%`; `18.7%`; `17.1%` | `32.3/61.1%` vs `31.9/36.8%`; `50.5/44.9%`; `45.2/5.9%` | — | `GLM-5.3` `93.5 tok/s`; `3.8 Flash` doubles `2027-01-01`; skip `DS V4 Pro` |

- **Effort cliffs & inversions (`2026-12-26`):**
  - *Downward cliffs:* `GLM-5.4` below `max` collapses non-hallucination (`88.1% -> 48.0%` high / `46.1%` low) and coding
    (`TB 4.1` `-9.1`/`-12.7 pp`); `MiniMax M4` below `max` collapses non-hallucination (`58.4% -> 39.2–40.4%` med–xhigh,
    `33.1%` low) and coding (`TB 4.1` `58.6% -> 41.9%` high); `Gemini Helium` drops `-10.2 AA` / `-19.2 pp` TB 4.1 from
    `high` to `med`, and `minimal` collapses non-hallucination (`84.2% -> 40.8%`); `GPT-6.3 Astra` `low` drops `-15.1
    AA` / `-21.5 pp` `FC 2.0`; `GPT-6.1 Terra` non-reasoning drops non-hallucination `65.5% -> 22.9%`; `Sonnet 5.5`
    collapses below `xhigh`; `Muse Ember 1.1` `high` drops `-12.1 pp` TB 4.1 vs `max` (`41.9%` vs `54.0%`) for only
    `$0.027/task`; `Qwen4-35B-A3B` halves TB 4.1 below `xhigh`.
  - *Inversions / reverse cliffs:* `Opus 5.6` and `Sonnet 5.6` show the largest `FC 2.0` drops from peak to `max`
    (`-3.4` and `-3.5 pp`: `Opus 5.6` `low 54.3% > high/xhigh 53.2% > max 50.9%`; `Sonnet 5.6` `high 52.4% > xhigh
    51.1% > max 48.9%`), and `Fable 5.2` High (`49.1%`) also edges xHigh/Max (`47.6%`/`48.8%`) while `GPT-6.2 Sol` Med
    (`41.4%`) edges High (`40.2%`). Both Claude 5.6 models also invert on Vals Index (`Opus 5.6` High `70.03%` > Max
    `68.66%`; `Sonnet 5.6` High `68.28%` > Max `67.54%`) with more timeouts at `max`. Conversely, `GPT-6.3 Astra`
    **guesses more as thinking increases** (Omniscience non-hallucination falls monotonically: `50.0%` Med → `47.0%`
    High → `41.8%` xHigh → `36.0%` Max → `33.7%` Persistent), and `DeepSeek V4.1 Flash` inverts on Vals Code Migration
    (`Low 57.2% > High 54.4% > Max 53.9%`).
- **Dominated traps & max-step cliffs (same provider & modalities; skip unless noted exception holds):** `Fable 5.2 Max`
  (`9.4x` `Opus 5.6 xHigh`, `-0.2 AA`; leads `HLE-D 80.2%` & `Briefcase 1778`), `Sonnet 5.6 Max` (`3.6x` `Opus 5.6 High`,
  `-1.9 AA`), `Sonnet 5.6 xHigh` (`2.0x` `Opus 5.6 Low`, `-1.3 AA`), `Opus 5.5` & `Sonnet 5.5` (all efforts vs Claude
  5.6; exceptions: non-Covered ZDR `Opus 5.5`, `Briefcase`/`GDPval` regressions, `frontier_llm`/`cryptanalysis`
  fallbacks), **`Haiku 5.5 High–Max`** (`1.5x–4.1x` `Sonnet 5.6 Low`, `-11.8` to `-19.7 AA`), `Astra Persistent` (`3.5x`
  `Astra Max`, `-0.7 AA`), `Terra Max` (`2.3x` `Sol Med`, `4.0x` slower), **`GPT-6 Luna High–Max`** (`1.4x–3.5x` `Terra
  Low`, `-0.6` to `-6.3 AA`), `Carbon High/Med/Low` (`2.0x–3.7x` `Neon`/`Helium`; exception: `Carbon Med` `95.8%`
  non-hallucination), `Hydrogen` (superseded by `Helium`), `Muse Wonder High` (`60x` `Ember 1.1 Max`, `-0.6 AA`;
  exception: factual recall `38.2%` vs `25.0%`, or hosts that strip Ember modalities such as Go lacking audio / Azure
  text+image only). Note `Helium High` (`$2.25`, `50.1`) slightly trails `Neon Med` (`$2.18`, `50.5`) on composite
  `$/task`, but beats `Neon Med` on `TB 4.1` (`58.6%` vs `55.1%`) and speed (`218` vs `124 tok/s`). *Max-step `$/pt`:*
  `Fable High->xHigh` `$7.35/pt`, `Grok High->xHigh` `$4.21/pt`, `Sonnet 5.6 xHigh->Max` `$2.68/pt`, `Opus 5.6
  xHigh->Max` `$2.54/pt`, `Astra xHigh->Max` `$2.11/pt`, `Neon High->xHigh` `$1.24/pt`.
- **Where sister evaluations diverge from composite AA (`2026-12-26`):**
  - *Test-pass vs PR mergeability:* `Kimi K3.1 Pro` is `#2` overall on AA `TB 4.1` (`69.2%`) yet scores only `25.5%` on
    `FC 2.0` (`+43.7 pp` gap, behind `Muse Ember 1.1` `29.7%`); `Ling 3.3 Flash` shows a similar `+37.2 pp` gap
    (`61.1%` vs `23.9%`).
  - *Knowledge work & PDFs:* `Opus 5.6` cuts output tokens 35–45% vs `Opus 5.5` at Med–Xhigh, nearly doubles High
    non-hallucination (`36.1% -> 65.3%`), drops leaked-answer cheating (`17.3% -> 3.3%`), raises strict tools to `256`,
    and leads `AutomationBench v1.5` (`91.8%`) and `ATLAS-Finance` (`30.7%`), yet trails `Opus 5.5` & `Sonnet 5.5` on
    `AA-Briefcase v1.1` (`1757` vs `1787`/`1804`) and deprecated `GDPval v2.1` (`1769` vs `1866`/`1838`). `Gemini
    Helium xHigh` (`1751` Briefcase at `$282` total suite cost vs `$2,029` Opus 5.6 Max) is a `7.2x` knowledge-work
    bargain; `Kimi K3.1 Pro` (`50.6%`), `Muse Wonder Full` (`50.0%`), `Kimi K3.2 Flash` (`49.0%`) and `Mistral 5 Flash`
    (`47.8%`) top `GDP.pdf v1.1`; `Qwen4 Max` leads `EnterpriseOps-Gym-AA` (`48.5%`).
  - *Long-context & visual evidence:* Advertised 1M–10M windows do not predict fragmented synthesis (`MLCR-AA`: `Opus
    5.6 Max` `58.9%`, `Sonnet 5.6` `47.8%`, `Astra` `41.1%`, `Kimi K3.1 Pro` `38.3%`, `Helium` `35.6%` vs `GLM-5.4`
    `20.6%`, `Carbon`/`Qwen4 Max` `19.4%`, `SubQ Savant 1.5` [4.19M ctx] `18.9%`, `MiMo-V2.6-Pro` `12.8%`). On
    scientific visual evidence (`VIALS-AA v2`), frontier labs (`Neon 71.1%`, `Astra 70.1%`, `Sonnet/Fable 69.2%`, `Opus
    5.6 67.8%`) lead open-weight peers by 20–40 pp (`MiniMax M4 47.9%`, `Kimi K3.1 Pro 44.5%`, `GLM-5.4 35.5%`, `Qwen4
    Max 31.8%`, `Step 5 8.5%`).
  - *Verbosity, `TTFAT` & cache dominance:* `GPT-6.2 Sol` (`57M` suite out tok) and `GPT-6.3 Astra` (`62M`) are concise
    vs marathon thinkers (`Helium xHigh 310M`, `Haiku 5.5 Max 304M`, `Fable 5.2 Max 273M`, `Neon xHigh 267M`,
    `Qwen4-35B 213M`, `DeepSeek Flash 205M`). Input/cache traffic accounts for `89%` of `GLM-5.4` suite cost (`86%`
    cache read on TB 4.1), `90%` of `Grok 4.7`, `86%` of `Mistral 5 Flash`, `80%` of `Qwen4 Max` and `69%` of `Kimi
    K3.1 Pro`. Open-weight `TTFT` (`0.8–3.8s`) hides `25–164s` `TTFAT` (`Kimi K3.1 Pro 3.8s -> 163.8s`, `MiniMax M4
    1.1s -> 119.0s`).
- **Cross-leaderboard calibration (`2026-12-26` — Vals AI v2.3, `tbench.ai` 330-trial, Arena):**
  - *Vals AI v2.3 (as of `2026-12-22`):* `#1 Astra` (`71.74%`, `$19.70`), `#2 Fable 5.2` (`70.35%`), `#3 Opus 5.6 High`
    (`70.03%`, `$10.98`; Max drops to `68.66%` at `$27.30` with higher Code Migration timeouts), `#4 Neon` (`69.76%`, `#1`
    Finance `68.31%`), `#8 Sonnet 5.6 High` (`68.28%`, `$6.10`), `#12 Helium` (`63.55%`, `$1.66`, `9m10s`), `#15
    MiniMax-M4` (`61.90%`, `$2.35`), `#16 Ember 1.1` (`61.72%`, `$0.14`), `#17 DeepSeek V4.1 Flash` (`61.46%`), `#18
    Kimi K3.1 Pro` (`61.15%`), `#19 Mistral 5 Flash` (`60.25%`), `#28 GLM-5.4` (`56.09%`, `$6.39`). On Vals RSI Index,
    `Opus 5.6`'s `#1` (`43.4%`) relies on imputing `Opus 5.5` for 2 refused AI-R&D tasks (`18.5%` if scored zero); on
    Vals TB 4.1, `Opus 5.6` hit fallbacks on `26/198` runs (`3/3` LLM-training blocked vs `0/3` on `Sonnet 5.6`;
    `-7.6 pts` TB 4.1 if failed) vs `12/198` on `Sonnet 5.6`.
  - *Official `tbench.ai` TB 4.1 (330 trials) & scaffold effects:* `Opus 5.6` (`Claude Code`, `70.30%`, `$3.7k`),
    `Sonnet 5.6` (`Claude Code`, `69.39%`, `$1.7k` — `+6.8 pp` over AA/Vals `Mini-SWE-agent` `62.6%`, closing within
    `0.9 pp` of Opus 5.6 at 45% cost), `Astra` (`Codex`, `68.18%`, `$1.7k` vs `71.72%` Vals `Mini-SWE-agent`), `Carbon`
    (`agy`, `64.55%`), `Sol` (`Codex`, `61.52%`, `$349`), `Neon` (`agy`, `61.21%`), `Helium` (`agy`, `60.61%`, `$742`),
    `Kimi K3.1 Pro` (`Claude Code`, `59.70%`, `$1.1k`), `DeepSeek V4.1 Flash` (`Claude Code`, `56.97%`, `$69`), `Ember
    1.1` (`Muse Code xhigh`, `47.27%`, `$34` — `+1.8 pp` vs AA xHigh `45.5%`), `Qwen4 Max` (`mini-swe-agent`, `45.15%`),
    `GLM-5.4` (`44.24%`), `GLM-5.3` (`41.21%`). (`Kimi K3.2 Flash`, `MiniMax-M4`, `Step 5`, `SubQ Savant 1.5` absent as
    of `2026-12-26`.)
  - *Arena (Dec 21–25 secondary reports; ranks unconfirmed directly):* `Opus 5.6 (High)` debuted on WebDev (`1,853`,
    behind `Astra Max` `1,938`) and Agent Arena Task Outcome (`1,454`); `Sonnet 5.6 (Max)` on Agent Arena (`1,387`
    Outcome / `1,341` Agent Index); `Kimi K3.2 Flash (Max)` on WebDev (`~1,776–1,780`) and Coding (`1,268`).
- **Host fidelity, reliability & cache-hit variance (`2026-12-26`, AA `/leaderboards/providers` & Vals):**
  - *Silent serving defects behind `0%` HTTP errors:* Failing `glm-5.3`/`glm-5.3-flash` hosts score normal `BFCL-500`
    (`52–57%`) with `0%` errors yet collapse on `HLE-250` via premature cutoff (`Scaleway` `67.2%` / `7.6%` HLE;
    `FriendliAI` `76.6%` / `78.6%`; `Wafer` `83.2%`) or runaway looping (`LithosAI Ultra Chat` `73.3%` / `2.38x`
    reasoning tokens). On `DeepSeek V4.1 Flash`, `Modal (Fast)` falls `below` ref (`96.8%`, `BFCL 41.7%`); on `Kimi
    K3.1 Pro`, `SiliconFlow` falls `below` ref (`97.1%`). Host quality is model-specific: on Vals Inference Provider
    Index (`2026-11-10`), `Fireworks` beat 1P on DeepSeek Flash & Kimi K3 yet collapsed `-41 pp` on MiniMax-M3 coding,
    and `FriendliAI` matches ref on `glm-5.4` (`101.2%`) while breaking `glm-5.3`.
  - *Cache-hit blow-ups:* Lower hit rates multiply `$/task` `1.6x–3.4x` at identical or cheaper list rates: `Verda`
    (`Kimi K3.1 Pro` `59.0%` hit → `$13.43` vs `Modal` `$3.92`; `GLM-5.4` `61.5%` → `$16.21` vs `Modal` `$6.45`) and
    `Google Vertex` (`Sonnet 5.5` `95.3%` → `$17.66`, `6.0x` cache writes vs `Bedrock` `$10.89`). Combined with higher
    rate tiers, misses compound further (`Verda` `DeepSeek Flash` `75.8%` hit + `2x` CR → `$5.08`, `4.3x` 1P;
    `Databricks Fast` `79.8%` hit + `2x` list → `$8.43`, `7.2x` 1P, `7.3%` err).
  - *Live error rates & top open-weight hosts:* Z.ai `glm-5.4` errors rose `2.3% -> 5.8%` (`Systalyze` `392 tok/s` /
    `Modal` `326 tok/s` ZDR / `Mistral` `$4.68` ZDR are `0%` err; `Crusoe`/`Baseten` `3.0%`; `Multiverse` `1.9%`
    accuracy-untested). `Kimi K3.1 Pro`: `Systalyze` (`380 tok/s`, `0%`, non-OR) and `Modal` (`$3.92`, `132 tok/s`,
    `0%`, ZDR) outperform slow 1P (`32.7 tok/s`). `DeepSeek V4.1 Flash`: `Crusoe` dropped `31% -> 0.0%` (`$2.25/task`);
    avoid `Makora` (`10.2%` err), `Databricks Fast` (`7.3%`), `Novita` (`4.0%`), `LithosAI Ultra Chat` (`3.4%`,
    `$13.10`); strong ZDR hosts include `CoreWeave`, `Parasail`, `Together` (see OpenRouter `2026-11-22` notice below),
    `DigitalOcean`, `Modal` (`0.5x` OR promo) and `Fireworks` (AA accuracy untested on `1214`). Frontier clouds:
    `gemini-4-carbon` `7.8%` err (down from `9.4%`; `neon 2.3%`, `helium 0.0%`, `argon` Vertex `7.4%` / AI Studio
    `10.9%`); `Azure` `claude-fable-5-2` Fast hits `7.5%` err at `$59.63` vs `0.0%` Anthropic Fast.
- **Mistral 5 Flash bounded-coding pilot (`2026-12-18`):** All arms (`mistral-high/max`, `ember-high/xhigh`,
  `deepseek-high`) passed `18/18` bounded tasks, but Mistral lagged `2.8x–5.5x` on multi-file edits (`726.5s` high /
  `1,143.5s` max vs `255.0s` `ember-high`, `207.9s` `deepseek-high`).
- **Local hardware fit:** `Muse Glimmer 1.5` (30B dense) beats `Qwen4-35B-A3B` sharply (`AA 31.0` vs `24.0`, `3.7x`
  fewer output tokens), but decode collapses if weights spill to RAM: 4-bit (`15.7–16.4 GB`) needs `24 GB+` VRAM /
  `32 GB+` unified memory; on `16 GB` GPUs test 2/3-bit quants (`12.4–14.1 GB`) vs `Qwen4-35B-A3B` (MoE tolerates RAM
  spill).

## Role fit and gotchas

- **Frontier planning, hard debugging & cross-family review:** `gpt-6.3-astra` High/xHigh (fastest decision turnaround;
  watch monotonically falling non-hallucination above `medium`—keep citation/review grounded in files and tools),
  `claude-opus-5-6` Med/High (strong default for ordinary engineering and source-code review; `medium` `$1.62` beats
  `sonnet-5-6` `high` `$1.42` across every AA v5.1.1 metric; avoid blind `max`—`5.2x` High cost, `26.5m`, lower `FC 2.0`
  and Vals Index; switch to `claude-opus-5-5` for ZDR-strict API, `frontier_llm`/`cryptanalysis` fallbacks or
  Briefcase/GDPval-sensitive knowledge work, and to `gpt-6.3-astra` for recurring `cyber`/`bio` fallbacks),
  `claude-fable-5-2` High, `gemini-4-neon` High/xHigh (flat 1M native audio/video/Office + `86%` non-hallucination).
  Always pass `--effort` explicitly for `Opus 5.6` (API/Claude Code default `medium`, Orca reports `high`). Hold
  `gemini-helium`, `kimi-k3.1-pro`, `glm-5.4` and `minimax-m4` off open architecture, security-boundary planning and
  multi-wave orchestration when frontier routes are available.
- **Everyday scoped builds, investigation & research:** `gpt-6.2-sol` Med/High (cheapest high-scoring coding workhorse),
  `claude-sonnet-5-6` Med/High (explicit `--effort`; on `Claude Code`, `Sonnet 5.6 Max` closes within `0.9 pp` of `Opus
  5.6 Max` on `tbench.ai`, while on API `xhigh`/`max` are dominated by `Opus 5.6 Low`/`High`; fits non-Covered ZDR API
  lanes on Bedrock/Vertex, scoped builds, or LLM-pretraining tasks where `Opus 5.6` hits its classifier),
  `gemini-helium` High (keep `high` floor—`med` drops `-19.2 pp` TB 4.1 and `minimal` collapses non-hallucination to
  `40.8%`; strong `84.2%` non-hallucination for research/media extraction; `xhigh` is a `7.2x` Briefcase bargain),
  `claude-sonnet-5-5` at `xhigh`/`max` only, `gpt-6.1-terra` Low–High for visual/UI drafting (avoid `non-reasoning` and
  `max`).
- **Bounded work, third-family reviews & parallel sweeps:**
  - `muse-ember-1.1` **`max`** (lowest verified task cost `$0.093`, flat 1M multimodal; default to `max` over `high`
    for `+12.1 pp` TB 4.1 at `+$0.027`; weak `25.0%` factual recall—back with runnable checks or stronger verifier).
  - `deepseek-v4.1-flash` High/Max (MIT open-weight, vision, `0.5x` off-peak, `56.97%` `tbench.ai`; low `35.8–40.3%`
    non-hallucination—pair with runnable checks; verify host fidelity and Go `2026-12-31` ZDR renewal).
  - `kimi-k3.1-pro` **`max`** (strongest sub-frontier `TB 4.1` `69.2%` AA / `59.7%` `tbench.ai`, `#1` `GDP.pdf` `50.6%`,
    `0d` ZDR on OpenCode Go `$60/mo` lane with no renewal cliff; best bounded third-family Go reviewer—note weak `25.5%`
    `FC 2.0`, slow `32.7 tok/s` 1P, `0.333%`/1M Go cache-read burn, and unverified AA `high`; on API use fast 3P hosts
    like `Modal` or `Systalyze`).
  - `kimi-k3.2-flash` (`max`, `#1` sub-frontier AA `43.65`, `#5` Arena WebDev; cheap cache reads `$0.006/M`, `0d` ZDR
    on Go `$15/mo` lane, but closed weights, direct API not GA, `0` OpenRouter ZDR, cache-write cost disputed, AA speed
    and `tbench.ai` pending—watch before adopting as default).
  - `ling-3-3-flash` (MIT, `2026-12-25`, `#1` MIT open-weight AA `41.1`, `61.1%` TB 4.1, `79.2%` non-hallucination—watch
    once hosted pricing, speed and ZDR settle).
  - `minimax-m4` (`max` only—avoid below `max` due to `58.4% -> 39.2%` non-hallucination cliff; weights not downloadable
    and keep private data off MiniMax direct after its Nov 2026 forwarded-URL monitoring incident—use verified
    OpenRouter ZDR hosts `Modal`/`Fireworks` if needed).
  - `glm-5.4` **`max`** (strictly `max`-only opt-in specialist for tiny low-cache PDF or `88.1%` non-hallucination
    slices; `$6.57/task` API or `43.8%` base Go per AA task; `glm-5.3` is superseded by `kimi-k3.1-pro` /
    `deepseek-v4.1-flash` / `muse-ember-1.1` despite its `$200/mo` Go lane due to `40.9%` TB 4.1).
  - *Niche / skip:* `step-5` (`+32.1` Omni net, weak `8.5%` VIALS visual evidence); `qwen4-max` (`#1` EnterpriseOps
    `48.5%`, `0` OR ZDR, `24.3%` base Go/AA task); `subq-savant-1.5` (4.19M ctx but `18.9%` MLCR-AA, `32K` OR output
    cap, non-ZDR on Go/OR); `grok-4.7` (skip on API: `$16.07/task` for `AA 34.4`, `25.3%` TB 4.1).
- **Triage & local privacy-first lanes:** `gpt-6-luna` Low/Med or `claude-haiku-5-5` Low/Med only (avoid `High–Max` on
  both—dominated by `Terra Low` / `Sonnet 5.6 Low`). `Muse-Glimmer-1.5-30B` for local zero-marginal-cost coding when
  VRAM fits; keep verification on tools and primary files (`20.9%` Omniscience accuracy).

## Billing and data terms

- **OpenAI:** `>272K` input doubles input/cache/cache-write and multiplies output `1.5x` for the whole request. Cache
  writes cost `1.25x` (30m) or `2.5x` (12h Responses API). Fast is `2x`; Ultrafast promo (`3x`, eligible models incl.
  `gpt-6.2-sol`, **excluding** `gpt-6.3-astra`, *(secondary)*) ends `2027-02-28` PT and rises to `6x` on `2027-03-01`.
  Regional residency adds `10%`.
- **Anthropic:** Cache writes cost `1.25x` (5m) / `2x` (1h). `claude-haiku-5-5` jumps `5x` above `100K` prompt tokens.
  Claude 4.7+ tokenizer is ~30% denser. US-only (`inference_geo: "us"`) adds `1.1x`. `claude-opus-5-6` and
  `claude-fable-5-2` are Covered Models requiring 30-day API retention by default (`0` OpenRouter ZDR) unless Legacy ZDR
  exemption or EFS ZDR beta applies (`400` API / `403` Google-managed Vertex otherwise); `claude-opus-5-5` and
  `claude-sonnet-5-6` are not Covered Models (standard commercial ZDR; `2` OpenRouter ZDR each on Bedrock/Vertex).
  Claude 5.6 has an Oct 2026 knowledge cutoff, drops `output-300k-2026-03-24` (`128K` sync max out), and uses
  account-bound one-way thinking blocks (`400` on editing earlier turns by default); `Opus 5.6` fast mode (`$8/$40`, up
  to `2.5x`) remains Google Cloud only as of `2026-12-26` *(secondary)*; holiday 50%-reduced usage promo runs
  `2026-12-21` to `2027-01-03` on eligible plans *(secondary)*. *Safeguard fallbacks (automatic in first-party products,
  opt-in on API):* ordinary secure coding and source-code vuln discovery are allowed at GA (`<1%` defensive false
  positives); triggers downgrade by domain—`cyber` (compiled-binary vuln discovery, exploit or defensive security
  outside Cyber Verification Program): `Opus 5.6 -> Opus 4.8`, `Sonnet 5.6 -> Sonnet 5`; `frontier_llm` (pretraining
  research and nonstandard ML kernels; training-time reductions also limit knowledge): `Opus 5.6 -> Opus 5.5`, while
  `Sonnet 5.6` has no pretraining classifier (nonstandard kernels only `-> Sonnet 5`); `cryptanalysis` and adjacent
  theoretical math: `Opus 5.6 -> Opus 5.5`, `Sonnet 5.6 -> Sonnet 5.5`; `bio`: `Opus 5.6 -> Opus 5`, `Sonnet 5.6 ->
  Sonnet 5.5`.
- **Google:** Flat 1M pricing on Carbon, Neon, Hydrogen and Helium (implicit caching only on Helium/Hydrogen; no
  `eu`/DRZ on Helium Vertex; Antigravity caps Helium at 512K and shares Neon's quota bucket). Free API tier trains
  Google products (Paid does not). Verified scheduled changes on `ai.google.dev`: `gemini-3.8-flash` doubles `2027-01-01`
  (`$0.75 -> $1.50` in, `$3.75 -> $7.50` out, `$0.50 -> $1.00/1M/hr` storage; note `models.dev` already displays
  post-Jan-1 rates early); Gemini 4 cache writes cost `1.25x` starting `2027-01-12` (adding a 5m minimum TTL for `0.05x`
  reads, with opt-out). Individual Antigravity plans train by default unless **Telemetry** is toggled off in Settings
  (not ZDR even off; Team/Workspace disable training by default). AI Studio offers `0.5x` flex and `1.8x` priority tiers.
- **Meta:** Direct pay-as-you-go Model API dropped standalone Contributor-tier endpoints *(secondary)*; Standard mode
  (flat 1M, no training) now governs Ember 1.1, Spark 1.3 and Wonder 1.0 on direct API. Muse Code subscriptions still
  default to training-eligible Contributor mode unless disabled. Local `Glimmer 1.5` is Apache 2.0.
- **DeepSeek:** Peak Mon–Fri `01:00–04:00Z` & `06:00–10:00Z` (excluding Chinese public holidays); off-peak `0.5x`
  (`$0.15/$0.60/$0.003`). Third-party hosts vary sharply in price, cache hit rate and error rate (`60` verified ZDR
  endpoints on OpenRouter; watch `Makora 10.2%`, `Databricks Fast 7.3%`, `Modal Fast` `BFCL 41.7%`).
- **Moonshot (Kimi):** Direct API (`api.moonshot.ai`) offers enterprise ZDR on request. `kimi-k3.1-pro` has `37`
  verified OpenRouter ZDR endpoints (`safety_retention: false`). `kimi-k3.2-flash` is not yet GA on Moonshot direct API
  ("contact sales"), has `0` OpenRouter ZDR, and shows a cache-write pricing discrepancy (`$0.60/M` `2.0x` on AA vs
  `$0.30/M` `1.0x` on OpenCode Go vs implicit/none on OpenRouter)—verify billing before heavy multi-turn runs.
- **MiniMax:** In Nov 2026 MiniMax confirmed that an internal security-monitoring process logged and probed URLs from
  forwarded API requests, including ZDR and no-collection requests; MiniMax states the process is now disabled for B2B
  traffic. OpenRouter keeps MiniMax direct off ZDR (`minimax-m4` retains only `2` OpenRouter ZDR hosts: `Modal NVFP4`
  and `Fireworks`, `safety_retention: false`). Weights for `MiniMax-M4` are not downloadable despite vendor open-weight
  framing (`open_weights: false` on Go/`models.dev`).
- **Alibaba (Qwen), StepFun, SubQ & xAI:** DashScope Intl (`qwen4-max`: no training, <=30d default, enterprise ZDR;
  `0` OR ZDR; `1.25x` explicit cache write on OR). `step-5` has `1` OR ZDR (`Together`; see OpenRouter `2026-11-22`
  notice below). `subq-savant-1.5` direct API has <=60d default / enterprise ZDR on request, `0` OR ZDR, `32K` OR output
  cap. `grok-4.7` doubles above `200K` (`$4/$12/$1`), offers self-serve ZDR via `x-zero-data-retention: true` (disables
  stateful Responses/Files/Batch), and has `4` OR ZDR endpoints.
- **Mistral:** `mistral-5-flash` remains Public Preview (Mistral 5 open-weight license w/ `>$1B` rev clause); Mistral's
  own ZDR docs exclude Labs/Public Preview models. As of `2026-12-26`, OpenRouter lists `1` verified ZDR endpoint
  (`mistral/zdr`, `safety_retention: false`, `0.5x` promo `$0.105/$0.30/$0.0125`) beside non-ZDR `mistral/contributor`—
  confirm contractual Preview terms before sending private repos. Multi-turn reasoning must replay `ThinkChunk`.
- **Z.ai (`GLM-5.4` / `GLM-5.3`):** Direct API (`$1.40/$4.40/$0.26`; Singapore DPA, no Business API training except
  abuse/feedback, ZDR by agreement) enforces reasoning (`clear_thinking: false` default on `glm-5.4`). *GLM Coding Plan*
  (`$18+/mo`): `glm-5.4` grants `1.5x` more quota than `glm-5.3` (`4.6/1.1/16` vs `6.9/1.7/24` multipliers; `0.5x`
  off-peak outside Mon–Fri `14:00–18:00 UTC+8`), aliasing `med->high`, `xhigh->max`, disabled `->low` (individual plan
  retention unconfirmed). *OpenRouter:* `z-ai/glm-5.4` expanded to **`21` verified ZDR endpoints** (`safety_retention:
  false`, incl. `Mistral`/`Baseten`/`Morph` `$0.18/M` cache read, `Modal`, `Friendli`, `Bedrock`); `Z.AI` and `Alibaba`
  are non-ZDR; `z-ai/glm-5.3` has `42` ZDR endpoints (avoid unverified FP4 or accuracy-broken hosts).
- **OpenCode Go (`42` live models, `2026-12-26`):** Shared allowance (`5h 20%`, `weekly 50%` Mon `00:00 UTC`; `% burned =
  list $ ÷ lane $`). Base Go / Plus / Teams monthly lanes & ZDR: `$200/$400/$205` `glm-5.3` (`0d`); `$100/$200/$105`
  `deepseek-v4.1-flash` (`0d*` — **monthly ZDR renews `2026-12-31`**, docs require `Global` region despite JSON
  `limited_regions: false`); `$60/$120/$65` `kimi-k3.1-pro` (`0d`, no cliff, `0.333%`/1M CR, `7.59%`/AA task);
  `$20/$80/$25` `glm-5.3-fast` (new `2026-12-20`), `kimi-k3.1-pro-fast`, `minimax-m3.1-flash`; `$15/$60/$20`
  `kimi-k3.2-flash` (`0d`, `0.040%`/1M CR, `10.9%`/AA task), `glm-5.4` (`0d`, `1.733%`/1M CR, `43.8%`/AA task, no video),
  `minimax-m4` (`0d` JSON flag—weigh against MiniMax's Nov 2026 forwarded-URL monitoring incident), `qwen4-max` (`0d`,
  `24.3%`/AA task), `step-5` (`0d`, `12.7%`/AA task). **Non-ZDR on Go (`30d+`, keep off private repos):**
  `subq-savant-1.5`/`1.4` (`$30` lane, `30d`, `limited_regions: true`), `muse-ember-1.1` (`$60` lane, `30d`—use Meta
  direct), `grok-4.7` (`30d`), `claude-haiku-5-5`/`gpt-6-luna` (`30d`), `gemini-4-argon` (`55d`), and training-enabled
  `beam-contributor` / `iceman-contributor-free`.
- **OpenRouter router mechanics, `Safety Retention` & provider notices (`2026-12-26`):** Sticky routing hashes the first
  system + first user message (60m TTL; pass `session_id` or `prompt_cache_key` to pin turn 1), and **specifying
  `provider.order` disables sticky routing**. OpenRouter's `/endpoints/zdr` API mixes strict ZDR with
  **`safety_retention: true`** endpoints (which may retain prompts—sometimes unflagged—for abuse prevention, though
  Google Vertex retains only classifier-flagged prompts; non-Enterprise accounts allow safety retention by default while
  strict `ZDR only` blocks it). As of `2026-12-26`, **100% of OpenRouter ZDR entries** for `gemini-4-neon`,
  `gemini-4-carbon`, `gemini-helium`, `gpt-6.3-astra`, `gpt-6.2-sol` (OpenAI/Azure only; Vertex/Bedrock are non-ZDR) and
  `muse-ember-1.1` carry `safety_retention: true`. OpenRouter's `2026-11-22` incident notice also disclosed past
  security/prompt-leakage events involving `Together` (June–July 2026 requests) and several other third-party hosts
  (`Prime Intellect`, `Novita`, `Phala`, `GMI`, `Atlas Cloud`, `StreamLake`)—check current notices even when a host
  remains in the ZDR list. Regional surcharges add `+10%` on US Bedrock/Mistral and `+25%` on US Fireworks/Together
  endpoints.

*Scope note:* Snapshot covers published provider docs, AA v5.1.1, Vals AI v2.3, Arena, official `tbench.ai` TB 4.1,
OpenRouter, OpenCode Go and `models.dev` catalogs as of `2026-12-16`..`2026-12-26`. Verify live account eligibility,
active ZDR/telemetry settings and harness model catalogs before dispatch.
