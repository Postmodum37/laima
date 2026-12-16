# Model routing report · 16 December 2026

**Astra Medium is worth trying when someone is waiting for a decision. Sol High is worth testing on long builds.**
Astra Medium matched Sol Max on rounded score and cost, finishing in about a quarter of the time. Sol High gave
up two points for a lower task cost, and Sol's standard input, output and cache read rates were a quarter of
Astra's. The benchmark already includes multi-turn work (3.14M cumulative input tokens for Sol Max). It cannot
tell us how much a particular build will save.

Use the [routing guide](model-routing.md) to evaluate candidates for a role. Jump to the [comparison](#comparison),
[corrections](#corrections), [billing](#billing) or [sources](#primary-sources).

## Where the choice changes

- **Bounded work.** For tests, lint or extraction with a reliable check, Ember 1.1 Max had the lowest cost in
  the table. The source flagged weak recall. Flash 1214 offers an open-weight alternative, but host errors and
  retries can outweigh a low quote. OMP 19.7 listed Ember 1.1 and Wonder 1.0 under its native `meta` provider.
  API billing alone implies no need for a custom endpoint.
- **Independent review.** For a Sol author, Opus is a candidate from another family. Fable and Opus Max placed
  first and second on Arena Agent and Coding. Fable Max also led the index, just ahead of Astra Max and Neon xHigh,
  at much higher cost and latency. These ranks cannot predict detection of a specific defect. Intermediate
  options included Opus xHigh (58 points, $6.05) and Fable High (62, $9.08, 15.3 min).
- **Long documents and media.** Neon Medium offers flat long-context pricing. Neon High scored 60 at $3.74 in
  11.7 min. Neon xHigh placed second on Arena Task Outcome (1,433) and fourth overall on Agent. Compare Hydrogen
  for throughput and Carbon for factual accuracy on the actual material. Carbon's five-day error rate was 9.4%
  on Artificial Analysis. Its factual benchmark measures a different risk. Check citations and missing evidence.
- **Popularity.** Arena combines signals from agent traces. OpenRouter ranked Flash 1214 first by coding tokens
  over 24 hours. Neither measures the cost of getting a change accepted.

## Comparison

The Gemini report *LLM Model Comparison Summary — December 2026* (PDF pp. 2–4 and companion CSV) supplied 19 rows.
An independent check matched the PDF extraction and recomputed both ratios for every row and range endpoint to
one decimal. A second pass reconciled the checks with provider and benchmark pages on 2026-12-16. The figures
below use the checked values. Parentheses show the original where it differed. Time ranges reflect changing
observations. Row 4 uses the model score across hosts.

Artificial Analysis (AA) Intelligence Index v5.0.2 weighted coding, knowledge work, science and general tasks
equally across nine evaluations. Task prices estimate API use with provider token counts where available and
typical cache hits. Dividing the score by cost or minutes obscures quality thresholds and amplifies rounding.
For example, Ember yields 530.4 points per dollar at full precision versus 512.5 using the rounded price.

| Row | Model and effort | AA | USD per task | Minutes | Evidence |
|---:|---|---:|---:|---:|---|
| 1 | Muse Ember 1.1 (Max) | 41 | $0.0773 ($0.08) | 10.1 | High |
| 2 | GPT-6 Luna (Max) | 28 | $0.20 | 8.3 | Medium |
| 3 | GPT-6.2 Sol (Medium) | 52 | $0.41 | 3.4 | High |
| 4 | DeepSeek V4.1 Flash 1214 (Max — 3rd-party) | 41 | By host ($0.32–0.36) | By host (10.9–11.2) | Corrected |
| 5 | GPT-6.2 Sol (High) | 55 | $0.56 ($0.65) | 5.0 (4.9) | Corrected |
| 6 | GPT-6.3 Astra (Medium) | 57 | $1.01 | 2.2–2.3 | Medium |
| 7 | GPT-6.2 Sol (Max) | 57 | $1.01 | 9.8–9.9 | Medium |
| 8 | DeepSeek V4.1 Flash 1214 (Max — Official) | 41 | $0.86 peak | 14.9–15.1 | Medium |
| 9 | Gemini 4 Neon (Medium) | 55 | $1.90 | 6.3 | High |
| 10 | Claude Haiku 5.5 (Max) | 37 | $1.87 | 14.8–14.9 | Corrected |
| 11 | Gemini 4 Hydrogen (xHigh) | 54 | $3.16 | 12.8–12.9 | High |
| 12 | GPT-6.3 Astra (Max) | 64 | $6.13 | 12.2–12.3 | High |
| 13 | Gemini 3.8 Flash (High) | 31 | $3.02 | 12.8 | High |
| 14 | Gemini 4 Neon (xHigh) | 62 | $6.44 | 20.7–20.8 | High |
| 15 | Gemini 4 Carbon (High) | 60 | $7.76 | 26.1–26.2 (26.5) | Medium |
| 16 | Muse Wonder 1.0 (Max) | 44 | $6.95 | 12.3 | Medium |
| 17 | Claude Opus 5.5 (Max) | 59 | $10.04 | 25.5–25.6 | Medium |
| 18 | Claude Sonnet 5.5 (Max) | 55 | $10.02 | 31.9–32.0 | Corrected |
| 19 | Claude Fable 5.2 (Max) | 65 | $26.54 | 41.9–42.0 | High |

High means the main figures matched primary tables. Medium flags timing, version or speed differences
(Luna showed 152 tokens/s against roughly 128 supplied, Wonder is the base version, distinct from Full).
Corrected means a source claim materially changed. AA marked Opus, Sonnet and Fable with Default Fallback.

## Corrections

- **Rows 2 and 5–7.** Sol High scored 55 at $0.56 in 5.0 min. The source used the cost of xHigh
  (56, $0.65, 6.0 min). Luna Low really did cost $0.0056 in 0.4 min, a gap in the first check, but scored
  only 10. For Sol Max, AA listed OpenAI Standard, Fast ($2, 5.9 min) and Ultrafast ($3.03, 4.2 min).
  Google's partner listing did not establish the CSV's Vertex 8.0 min (absent from the PDF), Vertex 85 tokens/s
  or Ultrafast 141 tokens/s.
- **Rows 4 and 8.** In two readings, Bitdeer cost $0.32 for 11.0–11.2 min, Fireworks $0.36 for 11.3–12.4 min,
  Makora $0.29 for 19.8 min and Parasail $0.32 for 26.5–27.4 min (9.9% errors in one reading). Crusoe cost
  $1.68 for 17.3 min (31% errors). Engy was absent among nine hosts. Uniform cache prices, surge exemptions,
  retention and regions remain unverified. Only the CSV labelled the direct price as peak. Off-peak would
  cost $0.43 at identical usage. The PDF omitted the holiday exception.
- **Rows 10, 17 and 18.** The suggested effort cuts saved money but lost substantial index points.
  Haiku Medium scored 25 at $0.34 (5.5× cost reduction), Low 19 at $0.12. Sonnet Medium scored 31 at $0.78
  in 3.5 min (12.85× reduction), High 41 at $1.64 and xHigh 50 at $4.09. Opus High scored 52 at $3.46 in 9 min.
- **Speed and causality.** Fable Max cost 4.33× as much and took 3.43× as long as Astra Max using source times.
  The 274k versus 44.6k tokens counted total output. Reasoning alone cannot be isolated from reuse and throughput.
  Flash 1214 emitted 208k tokens at 232 tokens/s. Its 14.9 min is 1.51× Sol Max's 9.9 min or 2.98× High's 5 min.
- **Cache writes.** The PDF missed OpenAI write charges. The second check corrected the first check's 12-hour
  multiplier from 2× to 2.5×. Google's scheduled change also limits the PDF's no-fee assumption.
- **Unsupported claims.** The checks found no matching evidence for Astra planning accuracy of 88.5%, Sol's
  73% versus 65% implementation result or 42–75% savings over 15–20 turns, Flash's 73.4% AutomationBench lead,
  DeepSeek's 31–34% request share, Opus's 19.8% developer share, paid spend leadership, Wonder's Active Memory
  advantage or universal role winners. Carbon's 88.58% AA-Omniscience non-hallucination implies 11.42% on that
  metric alone. It establishes neither universal leadership nor error-free answers.

## Billing

Standard API USD per million tokens (input/output/cache read) as of 2026-12-16, before premiums and tool fees.

- **OpenAI:** `gpt-6-luna` ($0.10/$0.50/$0.01), `gpt-6.2-sol` ($2/$10/$0.10), `gpt-6.3-astra` ($8/$40/$0.40). Above
  272K input tokens, all three double input/cache rates and multiply output by 1.5× for the full request. **Cache
  writes are not free on GPT-5.6+:** default 30-minute writes cost **1.25×** input and 12-hour writes (Responses API)
  cost **2.5×** input (total write rate replacing ordinary input, not an additive fee). Fast mode is 2× Standard;
  promotional Ultrafast (3×) on GPT-6.2 Sol ends `2027-02-28` PT, rising to 6× on `2027-03-01`. Regional data
  residency adds 10%. On `gpt-6-luna`, Chat Completions function calling requires `none` reasoning (use Responses API
  for reasoning with tools).
- **Anthropic:** Fable 5.2 ($8/$40/$0.20), Opus 5.5 ($4/$20/$0.20), Sonnet 5.5 ($2/$10/$0.10) and
  Haiku 5.5 ($0.10/$0.50/$0.01 up to 100K). Prompt cache writes cost **1.25×** (5m) or **2×** (1h).
  Haiku 5.5 jumps **5×** across the whole request above 100K total prompt tokens (counting cache reads
  and writes). Claude 4.7+ uses a newer tokenizer producing ~30% more tokens for the same text. US-only inference
  costs 1.1×. Claude Fable 5.2 requires 30-day retention unless legacy Zero Data Retention is expressly authorized.
- **Google (Gemini Developer API):** flat pricing across 1M context for Carbon ($4/$20/$0.20), Neon ($3/$15/$0.15) and
  Hydrogen ($1.50/$7.50/$0.075). Only Hydrogen among these three has a Free tier, and **Free-tier content is used to
  improve Google's products** (Paid tier is not). **Scheduled `2027-01-12`:** cache writes on all Gemini 4 models cost
  **1.25×** base input (with 5m minimum TTL for 95% read discount; opt-out available). **Scheduled `2027-01-01`:**
  Gemini 3.8 Flash doubles from $0.75/$3.75/$0.075 to $1.50/$7.50/$0.15 read (and $1.00/1M tok-hr explicit storage).
- **DeepSeek:** `deepseek-flash` served `DeepSeek-V4.1-Flash-1214` (1M context, 384K max output, vision).
  Peak rates ($0.30/$1.20/$0.006) apply Mon–Fri `01:00–04:00Z` and `06:00–10:00Z` except Chinese public holidays.
  All other hours are off-peak at half price ($0.15/$0.60/$0.003). Server-side web search/fetch tool fees were waived
  starting `2026-11-18` (returned context still bills as tokens).
- **Meta:** Standard mode (content not used to train Meta models) confirmed for `muse-ember-1.1` ($0.07/$0.35/$0.002)
  and `muse-wonder-1.0` ($4/$20/$0.20), both flat across context with no long-context premium (unlike `muse-ember-1.0`,
  which has a >200K cliff). Pay-as-you-go Contributor mode on Muse Spark ends `2026-12-16` 8am PT; note that **Muse
  Code subscriptions default to Contributor mode** (training-eligible) unless turned off in settings.

## Limits

A separate Ember High replay answered five questions about the earlier guide, including an exempt route and
a fallback. It tested interpretation only. The comparison did not reproduce benchmarks, test provider refusal,
verify account access, all modalities or speeds, measure invoices or compare accepted production outcomes.
Scheduled prices reflect announcements at the check date.

## Primary sources

Sources consulted on 2026-12-16. For AA use the effort tables. Model pages can open on Max.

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
- **Meta:** pricing & rate limits <https://ai.developer.meta.com/docs/pricing-rate-limits>; Ember
  <https://dev.meta.ai/docs/muse-ember>; Wonder <https://dev.meta.ai/docs/muse-wonder>
- **Benchmarks and rankings:** Artificial Analysis methodology
  <https://artificialanalysis.ai/methodology/intelligence-benchmarking>, provider tables
  <https://artificialanalysis.ai/providers/openai>, <https://artificialanalysis.ai/providers/anthropic>,
  <https://artificialanalysis.ai/providers/google>, and model/provider pages
  <https://artificialanalysis.ai/models/muse-ember-1-1>, <https://artificialanalysis.ai/models/muse-wonder>,
  <https://artificialanalysis.ai/models/deepseek-v4-1-flash/providers>,
  <https://artificialanalysis.ai/models/gpt-6-2-sol/providers>,
  <https://artificialanalysis.ai/models/gpt-6-2-sol>, <https://artificialanalysis.ai/models/gpt-6-3-astra>,
  <https://artificialanalysis.ai/models/claude-fable-5-2>, <https://artificialanalysis.ai/models/gemini-4-carbon>.
  Arena
  <https://arena.ai/leaderboard/agent>, <https://arena.ai/leaderboard/agent/code>,
  <https://arena.ai/leaderboard/agent/task-feedback>, <https://arena.ai/blog/agent-arena-methodology/>; OpenRouter
  <https://openrouter.ai/rankings?benchmark=coding>
