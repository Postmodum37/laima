# Model routing comparison snapshot (2026-12)

Dated cross-provider benchmark and pricing snapshot accompanying [`docs/model-routing.md`](model-routing.md). Use
this file as a dated screening baseline with explicit provenance and caveats, never as a universal ranking or an
override of `local/Laima/setup.md`.

## Provenance and confidence scale

- **Snapshot verified:** `2026-12-16` (all external URLs under § Primary sources checked on `2026-12-16`).
- **Source input:** an unverified December 2026 secondary summary (executive PDF report and 19-row CSV covering
  Artificial Analysis Intelligence Index v5, Arena/LMArena and OpenRouter). No raw external upload is stored in core.
- **Independent verification:** every row's arithmetic was recomputed, `pdftotext -layout` matched the extracted text,
  and benchmark/pricing/policy claims were independently checked against primary provider documentation, Artificial
  Analysis v5.0.2 pages, Arena leaderboards and OpenRouter rankings on `2026-12-16`.

Confidence labels used below:

- **High:** directly corroborated by primary provider pricing/docs or primary benchmark pages checked on `2026-12-16`.
- **Medium:** directionally corroborated, but sensitive to snapshot timing, host selection, effort mapping or
  methodology details (for example minor time-per-task drift or rounded derived ratios).
- **Low:** partial or weak primary corroboration; treat as a lead only.
- **Corrected:** primary evidence contradicts a figure or claim in the secondary summary; the verified correction is
  stated explicitly.
- **Unsupported:** no corroborating primary evidence found on `2026-12-16`; do not rely on the claim.

## All 19 source rows accounted for

All 19 configurations from the December 2026 source table appear below in source order. Figures in the source columns
are API-list-price estimates for Artificial Analysis Intelligence Index v5.0.2 tasks (nine evaluations, 25% each for
coding, knowledge work, science and general, using provider token counts and measured typical cache hits), not
subscription quota readings or guaranteed real-session costs. Synthetic ratios (`Intel. / $`, `Intel. / Min`) are
omitted as ranking columns because dividing an ordinal composite score by dollars or minutes distorts decisions;
recomputing them from displayed inputs matched all 19 rows at one decimal place (with cheap-row rounding distortion,
e.g. `41 / $0.0773 ≈ 530.4` vs `512.5` from `$0.08`).

**Availability classes:** `Harness/API` = listed by a first-party provider supported by Laima's stock harnesses
(`claude`, `codex`, `agy`, `freehand`, `omp`), subject to the user's actual account entitlements; `API/Custom` =
public provider or third-party host API requiring custom harness config (for example `omp` `models.yml` or
`freehand --api-base`), not a stock first-party CLI default. OMP 19.7 lists Ember 1.1 and Wonder 1.0 under its native
`meta` provider. API billing alone does not mean a custom endpoint is required.

| # | Source row (model & effort) | Provider / tier | Availability | AA v5 | Source $/task (verified) | Source min (verified) | List In / Out / Cache read (/1M) | Status & confidence | Key caveat or correction |
|-:|---|---|---|---:|---|---|---|---|---|
| 1 | Muse Ember 1.1 (Max) | Meta · Budget | Harness/API | 41 | $0.08 ($0.0773) | 10.1 (10.1) | $0.07 / $0.35 / $0.002 | High | Standard mode only (no training), flat across 1M context; pair weak factual recall with deterministic tests |
| 2 | GPT-6 Luna (Max) | OpenAI · Budget | Harness/API | 28 | $0.20 ($0.20) | 8.3 (8.3) | $0.10 / $0.50 / $0.01 | Medium | Observed ~152 tok/s vs source ~128; Low costs $0.0056/0.4m on AA but scores 10 (do not pair Max score with Low cost); >272K cliff |
| 3 | GPT-6.2 Sol (Medium) | OpenAI · Workhorse | Harness/API | 52 | $0.41 ($0.41) | 3.4 (3.4) | $2.00 / $10.00 / $0.10 | High | >272K input cliff (2× in/cache, 1.5× out); 30m/12h cache writes cost 1.25×/2.5× |
| 4 | DeepSeek V4.1 Flash 1214 (Max — 3rd-party) | DeepSeek · Budget+ (Open) | API/Custom | 41 | $0.32–$0.36 (host varies) | 10.9–11.2 (host varies) | Varies by host | Corrected | Synthetic range hides slow/unreliable hosts: AA shows Bitdeer $0.32/11.0m, Fireworks $0.36/12.4m, Makora $0.29/19.8m, Parasail $0.32/26.5m (9.9% err), Crusoe $1.68/17.3m (31% err); no "Engy" in AA's 9 hosts |
| 5 | GPT-6.2 Sol (High) | OpenAI · Workhorse | Harness/API | 55 | $0.65 (**$0.56**) | 4.9 (**5.0**) | $2.00 / $10.00 / $0.10 | Corrected | Source mixed Sol High's score (55) with Sol xHigh's cost ($0.65, AA 56, 6.0m); "42%–75% cheaper" loop claim unverified |
| 6 | GPT-6.3 Astra (Medium) | OpenAI · Flagship (Med) | Harness/API | 57 | $1.01 ($1.01) | 2.2 (2.2–2.3) | $8.00 / $40.00 / $0.40 | Medium | Fast frontier turnaround; 4× standard token rates vs Sol; AA cumulative input (>3M on Sol Max) shows this is not a pure single-turn tie; 88.5% planning claim unsupported |
| 7 | GPT-6.2 Sol (Max) | OpenAI · Workhorse | Harness/API | 57 | $1.01 ($1.01) | 9.8 (9.8–9.9) | $2.00 / $10.00 / $0.10 | Medium | CSV's "8.0 Vertex", prose "85 tok/s on Vertex" and "Ultrafast 141 tok/s" unconfirmed on AA (AA lists OpenAI Standard $1.01/9.9m, Fast $2.00/5.9m, Ultrafast $3.03/4.2m; Ultrafast promo ends 2027-02-28) |
| 8 | DeepSeek V4.1 Flash 1214 (Max — Official) | DeepSeek · Budget+ (Open) | API/Custom | 41 | $0.86 ($0.86 peak) | 14.9 (14.9–15.1) | $0.30 / $1.20 / $0.006 peak (50% off-peak) | Medium | Peak is Mon–Fri 01:00–04:00 & 06:00–10:00 UTC excluding Chinese public holidays (off-peak implies ~$0.43 at same usage); verbose (208k tok); 73.4% AutomationBench & 31–34% request share unverified |
| 9 | Gemini 4 Neon (Medium) | Google · Flagship (Med) | Harness/API | 55 | $1.90 ($1.90) | 6.3 (6.3) | $3.00 / $15.00 / $0.15 | High | Flat 1M context, paid tier only; 1.25× cache writes scheduled 2027-01-12 (opt-out available) |
| 10 | Claude Haiku 5.5 (Max) | Anthropic · Budget | Harness/API | 37 | $1.87 ($1.87) | 14.8 (14.8–14.9) | $0.10 / $0.50 / $0.01 (≤100K) | Corrected | 5× cliff >100K counting all input tokens (incl. cache); dialing Max→Medium cuts cost ($0.34) but drops AA 37→25 (Low: 19/$0.12), refuting "minimal quality loss" |
| 11 | Gemini 4 Hydrogen (xHigh) | Google · Workhorse | Harness/API | 54 | $3.16 ($3.16) | 12.8 (12.8–12.9) | $1.50 / $7.50 / $0.075 | High | Flat 1M; only Gemini 4 text model here with a Free API tier (note: Free tier content is used to improve Google products; Paid tier is not); 1.25× cache writes 2027-01-12 |
| 12 | GPT-6.3 Astra (Max) | OpenAI · Flagship | Harness/API | 64 | $6.13 ($6.13) | 12.2 (12.2–12.3) | $8.00 / $40.00 / $0.40 | High | #2 AA v5 (64); 4.33× cheaper & ~3.4× faster than Fable Max on AA, driven by total output (44.6k vs 274k), input reuse and throughput, not isolated reasoning alone |
| 13 | Gemini 3.8 Flash (High) | Google · Budget (Prev-Gen) | Harness/API | 31 | $3.02 ($3.02) | 12.8 (12.8) | $0.75 / $3.75 / $0.075 (doubles 2027-01-01) | High | On 2027-01-01 rises to $1.50/$7.50/$0.15 read (+$1.00/1M tok-hr cache storage), making cache reads 2× Hydrogen's while scoring far lower (31 vs 54) |
| 14 | Gemini 4 Neon (xHigh) | Google · Flagship | Harness/API | 62 | $6.44 ($6.44) | 20.7 (20.7–20.8) | $3.00 / $15.00 / $0.15 | High | #2 Arena Task Outcome (1,433; #4 overall Agent Arena); flat 1M; note Neon High scores 60 at $3.74/11.7m on AA; 1.25× cache writes 2027-01-12 |
| 15 | Gemini 4 Carbon (High) | Google · Flagship | Harness/API | 60 | $7.76 ($7.76) | 26.5 (26.1–26.2) | $4.00 / $20.00 / $0.20 | Medium | 88.58% AA-Omniscience non-hallucination (11.42% hallucination on that metric only — not a universal guarantee); AA 5-day error rate 9.4%; 1.25× cache writes 2027-01-12 |
| 16 | Muse Wonder 1.0 (Max) | Meta · Flagship | Harness/API | 44 | $6.95 ($6.95) | 12.3 (12.3) | $4.00 / $20.00 / $0.20 | Medium | Base Wonder (`muse-wonder-1.0`), distinct from Wonder Full; Standard mode only, flat context; trails peer flagships on AA v5 |
| 17 | Claude Opus 5.5 (Max) | Anthropic · Flagship | Harness/API | 59 | $10.04 ($10.04) | 25.5 (25.5–25.6) | $4.00 / $20.00 / $0.20 | Medium | #2 Arena Agent/Coding; AA notes Default Fallback; Opus High scores 52 at $3.46/9.0m (xHigh: 58/$6.05); "19.8% paid dev share" on OpenRouter unverified |
| 18 | Claude Sonnet 5.5 (Max) | Anthropic · Workhorse | Harness/API | 55 | $10.02 ($10.02) | 31.9 (31.9–32.0) | $2.00 / $10.00 / $0.10 | Corrected | Extremely verbose at Max; dialing Max→Medium cuts cost 12.85× ($0.78/3.5m) but drops AA 55→31 (High: 41/$1.64; xHigh: 50/$4.09), refuting "minimal quality loss" |
| 19 | Claude Fable 5.2 (Max) | Anthropic · Flagship | Harness/API | 65 | $26.54 ($26.54) | 41.9 (41.9–42.0) | $8.00 / $40.00 / $0.20 | High | #1 AA v5 (65) & #1 Arena Agent/Coding; highest API bill/wait; requires 30-day retention unless legacy ZDR authorized; AA notes Default Fallback; High scores 62 at $9.08/15.3m |

## Provider billing, cliffs and scheduled changes

Verified against official provider API documentation on `2026-12-16` (Standard pay-per-token USD per 1M tokens;
excludes subscription plans, regional/data-residency premiums and separate tool fees):

- **OpenAI:** `gpt-6-luna` ($0.10/$0.50/$0.01), `gpt-6.2-sol` ($2/$10/$0.10), `gpt-6.3-astra` ($8/$40/$0.40). Above
  272K input tokens, all three double input/cache rates and multiply output by 1.5× for the full request. **Cache
  writes are not free on GPT-5.6+:** default 30-minute writes cost **1.25×** input and 12-hour writes (Responses API)
  cost **2.5×** input (total write rate replacing ordinary input, not an additive fee). Fast mode is 2× Standard;
  promotional Ultrafast (3×) on GPT-6.2 Astra/Sol ends `2027-02-28` PT, rising to 6× on `2027-03-01`. Regional data
  residency adds 10%. On `gpt-6-luna`, Chat Completions function calling requires `none` reasoning (use Responses API
  for reasoning with tools).
- **Anthropic:** CSV rates confirmed for all four models. Prompt cache writes cost **1.25×** (5m) or **2×** (1h);
  cache reads are 0.025× on Fable 5.2 ($0.20), 0.05× on Opus 5.5 ($0.20) and Sonnet 5.5 ($0.10), and 0.1× on Haiku 5.5
  ($0.01 ≤100K). Haiku 5.5 jumps **5×** across the whole request above 100K total prompt tokens (counting cache reads
  and writes). Claude 4.7+ uses a newer tokenizer producing ~30% more tokens for the same text. US-only inference
  adds 1.1×. Claude Fable 5.2 requires 30-day retention unless legacy Zero Data Retention is expressly authorized.
- **Google (Gemini Developer API):** flat pricing across 1M context for Carbon ($4/$20/$0.20), Neon ($3/$15/$0.15) and
  Hydrogen ($1.50/$7.50/$0.075). Only Hydrogen among these three has a Free tier, and **Free-tier content is used to
  improve Google's products** (Paid tier is not). **Scheduled `2027-01-12`:** cache writes on all Gemini 4 models cost
  **1.25×** base input (with 5m minimum TTL for 95% read discount; opt-out available). **Scheduled `2027-01-01`:**
  Gemini 3.8 Flash doubles from $0.75/$3.75/$0.075 to $1.50/$7.50/$0.15 read (and $1.00/1M tok-hr explicit storage).
- **DeepSeek:** `deepseek-flash` currently serves `DeepSeek-V4.1-Flash-1214` (1M context, 384K max output, vision).
  Peak rates ($0.30/$1.20/$0.006) apply Mon–Fri `01:00–04:00Z` and `06:00–10:00Z` **excluding Chinese public holidays**;
  all other hours are off-peak at half price ($0.15/$0.60/$0.003). Server-side web search/fetch tool fees were waived
  starting `2026-11-18` (returned context still bills as tokens).
- **Meta:** Standard mode (content not used to train Meta models) confirmed for `muse-ember-1.1` ($0.07/$0.35/$0.002)
  and `muse-wonder-1.0` ($4/$20/$0.20), both flat across context with no long-context premium (unlike `muse-ember-1.0`,
  which has a >200K cliff). Pay-as-you-go Contributor mode on Muse Spark ends `2026-12-16` 8am PT; note that **Muse
  Code subscriptions default to Contributor mode** (training-eligible) unless turned off in settings.

## Explicit corrections and unsupported claims

Items from the December 2026 secondary summary that failed verification or required correction:

1. **OpenAI cache writes (Corrected):** PDF p.4 claimed "Unlike OpenAI, Google, and DeepSeek, Anthropic charges
   1.25× (5-min) or 2× (1-hr) input price to write cache entries." Primary OpenAI docs confirm GPT-5.6+ charges
   **1.25×** for default 30m cache writes and **2.5×** for 12h writes. Google also schedules **1.25×** Gemini 4 cache
   writes starting `2027-01-12`.
2. **GPT-6.2 Sol High cost & time (Corrected):** Source row 5 reported `$0.65` and `4.9 min` at AA 55. Artificial
   Analysis lists `GPT-6.2 Sol (high)` at **AA 55 / $0.56 / 5.0 min**, and `GPT-6.2 Sol (xhigh)` at **AA 56 / $0.65 /
   6.0 min**.
3. **Anthropic workhorse effort downgrade (Corrected):** PDF Rule 4 claimed dialing Sonnet 5.5 or Haiku 5.5 from Max
   to Medium cuts cost 5×–13× "with minimal quality loss." Cost ratios hold (12.85× and 5.50×), but AA v5 drops
   steeply: Sonnet `55 → 31` (-24 pts) and Haiku `37 → 25` (-12 pts; Low `19/$0.12`). Opus 5.5 High is `52` vs Max
   `59` (xHigh `58/$6.05`).
4. **GPT-6 Luna Low cost vs score (Clarified):** `$0.0056/task` at Low effort is confirmed on AA (`0.4 min`), but its
   AA v5 score is `10`, not Luna Max's `28`. Never pair the Max score with the Low cost.
5. **DeepSeek third-party hosts (Corrected):** Source row 4's `$0.32–$0.36` / `10.9–11.2 min` and PDF prose naming
   "Fireworks, Parasail, Engy" hide major host variance: on AA's 9-provider snapshot, Parasail takes `26.5 min` with
   `9.9%` error rate, Crusoe costs `$1.68` with `31.0%` error rate, and no "Engy" appears. Uniform cache rates,
   retention, region and surge exemption across third-party hosts are unverified.
6. **GPT-6.2 Sol on Vertex & Ultrafast tok/s (Unconfirmed):** Google lists Sol as a managed partner model, but AA's
   Sol Max provider table covers OpenAI endpoints only (`$1.01/9.9m` Standard, `$2.00/5.9m` Fast, `$3.03/4.2m`
   Ultrafast). CSV's `8.0 Vertex`, prose `85 tok/s on Vertex` and `141 tok/s` Ultrafast are unconfirmed.
7. **DeepSeek peak-hour schedule & timezone (Corrected/generalized):** Official peak hours exclude Chinese public
   holidays (omitted in PDF). Localized timezone conversions from the secondary report were removed so core stays
   timezone-neutral (`UTC` only).
8. **Causality and token-mix claims (Clarified):** Fable Max vs Astra Max ratios (`4.33×` cost, `3.43×` time) reflect
   AA total output (`274k` vs `44.6k`), input reuse and throughput, not isolated reasoning tokens alone. Flash 1214
   (14.9m) vs Sol Max (9.9m) is `1.51×`, not "nearly twice" (which requires comparing Flash against Sol High's 5.0m).
9. **Unsupported secondary prose claims:** no corroborating primary evidence was found on `2026-12-16` for:
   - "Highest planning accuracy (`88.5%`)" on Astra Medium;
   - "Pure code implementation (`73% vs. 65%`)" and "`42%–75%` cheaper in 15–20 turn coding loops" for Sol High vs
     Astra Medium;
   - "`AutomationBench (73.4%)`" leadership for DeepSeek V4.1 Flash 1214;
   - OpenRouter "`31%–34%` request volume share" for DeepSeek and "`19.8%` paid dev share" for Opus 5.5 (OpenRouter
     confirmed Flash 1214 #1 by 24h tokens on coding rankings, not those exact share or spend figures);
   - Universal "lowest hallucination rate" / "zero-hallucination" framing for Carbon (`88.58%` AA-Omniscience
     non-hallucination is `11.42%` hallucination on one benchmark, not a universal guarantee);
   - Role superlatives ("Best API Builder", "Strongest workhorse on real OSS repos", "Active Memory" advantage).
10. **Minor PDF-vs-CSV inconsistencies noted:** CSV row 7 included `(8.0 Vertex)` absent from PDF p.2; CSV row 8
    labeled `$0.86 (peak)` where PDF p.2 showed `$0.86`.

## Reconciled disagreements

Where metrics, benchmarks or reports point in opposite directions, resolve them by task shape rather than picking one
number:

- **Single-turn tie vs. multi-turn loop cost (Astra Medium vs. Sol High/Max):** Astra Medium and Sol Max tie on AA v5
  (`57`) and index cost (`$1.01`) with Astra ~4.3× faster (`2.3m` vs `9.9m`). However, AA already includes multi-turn
  agent evaluations (>3M cumulative input per Sol Max task), so calling it a pure single-turn tie misstates the
  benchmark. Because Astra's standard input, output and cache-read rates are all 4× Sol's, Sol High (`55`, `$0.56`,
  `5.0m`) is a strong trial candidate for long multi-turn builder loops, while Astra Medium fits fast interactive
  planning and reviews — validate on real harness tasks rather than assuming a fixed `42%–75%` discount.
- **Peak intelligence vs. cost and wait time (Anthropic vs. OpenAI vs. Google):** Claude Fable 5.2 Max leads AA v5
  (`65`) and Arena Agent/Coding (#1), with Opus 5.5 Max #2 on Arena Agent/Coding, while GPT-6.3 Astra Max (`64`) and
  Gemini 4 Neon xHigh (`62`, #2 Arena Task Outcome at `1,433`) finish far cheaper and faster on API billing. Use the
  high-cost flagship tier only when `Raise when` triggers fire and consent holds, or test intermediate efforts (`Opus
  5.5 xHigh` at `58/$6.05`, `Fable 5.2 High` at `62/$9.08`, `Neon High` at `60/$3.74`).
- **Low API price vs. host reliability and factual discipline:** Muse Ember 1.1 (`$0.0773/task`) and third-party
  DeepSeek Flash hosts (`$0.29–$0.36/task`) beat flagship APIs by an order of magnitude, but bring weaker factual
  recall, high verbosity or sharp host-to-host reliability/latency gaps. Restrict budget tiers to bounded,
  deterministically tested slices (`test`/`lint`/bounded sweeps) on verified endpoints.
- **Request/token volume vs. engineering fit:** OpenRouter token volume rewards low price and open weights, while
  developer preference in coding agents reflects tool reliability, instruction adherence and subscription inclusion.
  Neither popularity nor a single benchmark rank substitutes for checking role fit against `local/Laima/setup.md`.

## Primary sources

All checked `2026-12-16`:

- **OpenAI:** pricing <https://developers.openai.com/api/docs/pricing>; prompt caching
  <https://developers.openai.com/api/docs/guides/prompt-caching>; models
  <https://developers.openai.com/api/docs/models/gpt-6.3-astra>,
  <https://developers.openai.com/api/docs/models/gpt-6.2-sol>,
  <https://developers.openai.com/api/docs/models/gpt-6-luna>
- **Anthropic:** pricing <https://platform.claude.com/docs/en/about-claude/pricing>; models overview
  <https://platform.claude.com/docs/en/about-claude/models/overview>; Fable 5.2
  <https://platform.claude.com/docs/en/models/fable-5-2/overview>
- **Google:** Gemini API pricing <https://ai.google.dev/gemini-api/docs/pricing>; caching
  <https://ai.google.dev/gemini-api/docs/caching>; Hydrogen
  <https://ai.google.dev/gemini-api/docs/models/gemini-4-hydrogen>; Gemini 3.8
  <https://ai.google.dev/gemini-api/docs/whats-new-gemini-3.8>; Vertex partner models
  <https://cloud.google.com/vertex-ai/generative-ai/docs/partner-models/use-partner-models#multi-region>
- **DeepSeek:** pricing <https://api-docs.deepseek.com/quick_start/pricing>; thinking mode
  <https://api-docs.deepseek.com/guides/thinking_mode>
- **Meta:** pricing & rate limits <https://dev.meta.ai/docs/pricing-rate-limits>; Ember
  <https://dev.meta.ai/docs/muse-ember>; Wonder <https://dev.meta.ai/docs/muse-wonder>
- **Benchmarks and rankings:** Artificial Analysis methodology
  <https://artificialanalysis.ai/methodology/intelligence-benchmarking>, provider tables
  <https://artificialanalysis.ai/providers/openai>, <https://artificialanalysis.ai/providers/anthropic>,
  <https://artificialanalysis.ai/providers/google>, and model/provider pages
  <https://artificialanalysis.ai/models/muse-ember-1-1>, <https://artificialanalysis.ai/models/muse-wonder>,
  <https://artificialanalysis.ai/models/deepseek-v4-1-flash/providers>,
  <https://artificialanalysis.ai/models/gpt-6-2-sol/providers>; Arena
  <https://arena.ai/leaderboard/agent>, <https://arena.ai/leaderboard/agent/code>,
  <https://arena.ai/leaderboard/agent/task-feedback>, <https://arena.ai/blog/agent-arena-methodology/>; OpenRouter
  <https://openrouter.ai/rankings?benchmark=coding>
