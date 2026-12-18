# Model routing report · 16 December 2026

Volatile cross-provider snapshot verified on `2026-12-16` against primary provider docs, Artificial Analysis (AA)
provider/model tables, Arena leaderboards and OpenRouter rankings (Mistral 5 Flash Public Preview, released
`2026-12-17`, verified `2026-12-18` with a separate local OMP synthetic pilot). Use the durable
[routing guide](model-routing.md)
for authority, effort-flag translation and fallback rules; `local/Laima/setup.md` owns availability, spend and
assignments.

**Headline tradeoffs.** Mid-effort frontier tiers often beat blind `max`: `gpt-6.3-astra` at Medium matched
`gpt-6.2-sol` Max in a quarter of the time, while `gpt-6.3-astra` High and `gemini-4-neon` High kept near-frontier
quality well below `max` latency. On multi-turn API builds, `gpt-6.2-sol` High ran at a quarter of Astra's base rates
(AA includes multi-turn work: `3.14M` cumulative input tokens for Sol Max). Subscription quotas and real retry loops
still outweigh API benchmark cost per task.

Jump to: [Model catalog](#model-catalog) · [Strengths, limitations and use cases](#strengths-limitations-and-use-cases)
· [Comparison](#comparison) · [Billing](#billing) · [Corrections](#corrections) · [Limits](#limits) ·
[Primary sources](#primary-sources).

## Model catalog

Verified on `2026-12-16` from primary provider docs (Mistral 5 Flash added `2026-12-18`). Rates are Standard API USD
per 1M tokens (input / output / cache read) before cliffs, cache-write charges, fast tiers or regional surcharges
(§ Billing).

| Provider | Model (`API ID`) | Context / Max out | Input modalities | Efforts (API default) | Standard $/1M (In/Out/Cache) |
|---|---|---|---|---|---|
| OpenAI | GPT-6.3 Astra (`gpt-6.3-astra`) | 1.05M (922K in) / 128K | Text, image, audio; video via Responses `video_read` | `low`–`max`; `persistent` beta (omit effort; no `none`) | $8 / $40 / $0.40 |
| OpenAI | GPT-6.2 Sol (`gpt-6.2-sol`) | 1.05M (922K in) / 128K | Text, image | `low`–`max` (rejects `none`) | $2 / $10 / $0.10 |
| OpenAI | GPT-6.1 Terra (`gpt-6.1-terra`) | 1.05M (922K in) / 128K | Text, image | `none`, `low`–`max` (`medium`) | $1 / $5 / $0.05 |
| OpenAI | GPT-6 Luna (`gpt-6-luna`) | 1.05M (922K in) / 128K | Text, image | `none`, `low`–`max` (`medium`) | $0.10 / $0.50 / $0.01 |
| Anthropic | Claude Fable 5.2 (`claude-fable-5-2`) | 1M / 128K | Text, image, PDF | `low`–`max` (`high`; adaptive thinking always on) | $8 / $40 / $0.20 |
| Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | 1M / 128K | Text, image, PDF | `low`–`max` (`medium`; adaptive thinking always on) | $4 / $20 / $0.20 |
| Anthropic | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | 1M / 128K | Text, image, PDF | `low`–`max` (`high`) | $2 / $10 / $0.10 |
| Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | 1M / 128K | Text, image, PDF | `low`–`max` (`medium`) | $0.10 / $0.50 / $0.01 (<=100K) |
| Google | Gemini 4 Carbon (`gemini-4-carbon`) | 1M shared / 64K sync (1M bg) | Text, image, audio, video, PDF/Office/ODF | `low`, `medium`, `high` (`medium`; no `xhigh`/`max`) | $4 / $20 / $0.20 |
| Google | Gemini 4 Neon (`gemini-4-neon`) | 1M shared / 64K sync (1M bg) | Text, image, audio, video, PDF/Office/ODF | `low`, `medium`, `high`, `xhigh` (`high`; no `max`) | $3 / $15 / $0.15 |
| Google | Gemini 4 Hydrogen (`gemini-4-hydrogen`) | 1M shared / 64K sync (1M bg) | Text, image, audio, video, PDF/Office/ODF | `low`, `medium`, `high`, `xhigh` (`high`; no `max`) | $1.50 / $7.50 / $0.075 |
| Google | Gemini 3.8 Flash (`gemini-3.8-flash`) | 1M / 64K | Text, image, video, audio, PDF | `low`, `medium`, `high` (`medium`) | $0.75 / $3.75 / $0.075 (2x `2027-01-01`) |
| DeepSeek | DeepSeek-V4.1-Flash-1214 (`deepseek-flash`, MIT open-weight) | 1M / 384K | Text, image (vision) | `none`, `low`, `high` (default), `max` (`medium`/`xhigh` -> `high`, `minimal` -> `low`, `ultra` -> `max`) | $0.30 / $1.20 / $0.006 peak (0.5x off-peak) |
| Meta | Muse Ember 1.1 (`muse-ember-1.1`) | 1M / 524K | Text, image, video, audio, PDF | `minimal`–`max` (`max`) | $0.07 / $0.35 / $0.002 |
| Meta | Muse Spark 1.3 (`muse-spark-1.3`) | 1M | Text, image, video, audio, PDF | `minimal`–`max` (`high`) | $1.25 / $4.25 / $0.15 |
| Meta | Muse Wonder 1.0 (`muse-wonder-1.0`) | 1M | Text, image, video, audio, PDF | `minimal`–`max` (`max`; `Wonder Full` is Muse Code Power/Max only, no API ID) | $4 / $20 / $0.20 |
| Mistral | Mistral 5 Flash (`mistral-5-flash`, Public Preview, Ecosystem Open-Weight) | 1M / 256K | Text, image | `low`, `high` (default), `max` (mandatory reasoning; no `none`/`medium`/`xhigh`) | $0.21 / $0.60 / $0.025 |

Note: `gemini-4-argon` is deprecated and removed from Google AI Studio; since `2026-12-15`, API calls from existing
projects route to `gemini-4-carbon` at Carbon rates.

## Strengths, limitations and use cases

Match candidate families to the task's risk, latency, modality and review-independence needs (exact AA scores, costs
and times live in § Comparison):

- **Planning, hard debugging and cross-family review:**
  - *GPT-6.3 Astra:* strongest OpenAI reasoning with fast Medium/High/xHigh turnaround when someone waits for a
    decision. Limitations: 4x Sol rates, >272K cliff, video needs Responses `video_read` rather than raw video input,
    and `persistent` beta costs 3x Max for a lower AA score.
  - *Claude Fable 5.2 and Opus 5.5:* #1 (`1,433` Agent / `1,472` Coding) and #2 (`1,361` / `1,396`) on Arena; strong
    cross-family review counterparts to OpenAI or Google authors. Fable High and Opus xHigh avoid Max's steep latency
    and cost spike. Limitations: sharp AA drops at lower efforts, ~30% denser tokenizer (Claude 4.7+), no native
    audio/video input, and Fable 5.2 requires 30-day retention unless Legacy ZDR is expressly authorized.
  - *Gemini 4 Neon and Carbon:* native multimodal (video, audio, image, PDF/Office/ODF) and flat 1M context. Neon
    High/xHigh (#2 Arena Task Outcome `1,433`, #4 Agent `1,331`, #1 AutomationBench `79.3%`) fit cross-family reviews
    and long-document or media analysis. Carbon High reached `88.58%` AA-Omniscience non-hallucination. Limitations:
    Neon caps at `xhigh`; Carbon caps at `high` and had a `9.4%` five-day AA error rate.
- **Everyday coding, multi-turn builds and visual/UI tasks:**
  - *GPT-6.2 Sol:* balanced multi-turn coding workhorse at Medium/High with Fast (2x) and promo Ultrafast (3x).
    Limitations: rejects `none`, >272K cliff, text/image only.
  - *GPT-6.1 Terra:* visual reasoning, computer use and fast drafting at Low–High (supports `none`). Limitations: tool
    calling requires Responses API; Max is slower and weaker than Sol Max.
  - *Claude Sonnet 5.5:* fast Claude coding option at xHigh/Max; quality falls sharply at High and Medium.
  - *Gemini 4 Hydrogen:* fast everyday multimodal coding and media inspection with flat 1M pricing. Limitations: Free
    tier trains Google products (keep private code on Paid tier). Gemini 3.8 Flash doubles on `2027-01-01` and rarely
    beats Hydrogen.
- **Bounded work, parallel sweeps, extraction and triage:**
  - *Muse Ember 1.1:* lowest verified task cost (`Terminal-Bench 4.1 54.0%`, `AutomationBench 71.6%`), flat 1M
    multimodal input, Standard no-training API mode and native `meta` provider in OMP 19.7. Fits bounded tests, lint,
    extraction and parallel slices backed by strict checks. Limitations: weak factual recall (`24.97%` AA-Omniscience
    accuracy); keep verification on stronger checks or models.
  - *DeepSeek-V4.1-Flash-1214:* MIT open-weight alternative (`AutomationBench 73.4%`, `Terminal-Bench 4.1 53.0%`, 384K
    output, vision, off-peak half price). Limitations: third-party hosts vary widely in price, latency and error rate
    (up to `31%` on AA), with unverified uniform caching, retention and regions. OpenRouter ranked Flash first by 24h
    coding tokens, which measures traffic rather than accepted-change cost.
  - *Mistral 5 Flash (Public Preview):* 422B/24B-active open-weight MoE (`AA-Briefcase 1674`, `AutomationBench 71.4%`,
    `AA-Omniscience 36.73%` accuracy / `54.90%` non-hallucination, `7.4 min` AA Max). Matches Ember 1.1 and DeepSeek
    Flash on bounded synthetic OMP tasks (`18/18` at `high` and `max`), with a slightly lower overall slot median than
    `ember-high` (`12.1s` vs `13.3s`). Limitations: trails both peers on AA coding (`Terminal-Bench 4.1 44.4%`,
    `FrontierCode 2.0 24.9%`), costs ~10.7x Ember per AA Max task (`$0.83` vs `$0.0773`). In the local OpenRouter
    pilot, elapsed time summed across 18 slots was `726.5s` at `high` and `1,143.5s` at
    `max` (`max` added `+48%` cost and `+57%` summed elapsed with zero pilot gain) vs `255.0s` for `ember-high`.
    Public Preview is excluded from Mistral ZDR while OpenRouter exposes a training-eligible contributor endpoint
    (§ Billing).
  - *GPT-6 Luna and Claude Haiku 5.5:* ultra-low-cost routing and triage. Limitations: Luna requires `none` for Chat
    Completions function calling (use Responses API for reasoning with tools); Haiku hits a 5x cliff above 100K prompt
    tokens.
  - *Muse Spark 1.3 and Wonder 1.0:* Spark 1.3 is Meta's mid-tier multimodal agentic model; Wonder 1.0 is expensive on
    API relative to AA score (`Wonder Full` is Muse Code Power/Max only).

## Comparison

The 19 numbered rows below reconcile *LLM Model Comparison Summary — December 2026* (PDF/CSV) against primary provider
and AA pages on `2026-12-16`. Parentheses show the original summary value where it differed. AA Intelligence Index
v5.0.2 weights coding, knowledge work, science and general tasks equally across nine evaluations; task costs estimate
API use with typical cache hits. Do not rank by `AA / USD` or `AA / min`: dividing an ordinal score by small costs
obscures quality thresholds and amplifies rounding (Ember yields `530.4` pts/$ at full precision versus `512.5`
rounded).

| Row | Model and effort | AA | USD per task | Minutes | Evidence |
|---:|---|---:|---:|---:|---|
| 1 | Muse Ember 1.1 (Max) | 41 | $0.0773 ($0.08) | 10.0–10.1 | High |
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
| 16 | Muse Wonder 1.0 (Max) | 44 | $6.95 | 12.3–12.5 | Medium |
| 17 | Claude Opus 5.5 (Max) | 59 | $10.04 | 25.5–25.6 | Medium |
| 18 | Claude Sonnet 5.5 (Max) | 55 | $10.02 | 31.9–32.0 | Corrected |
| 19 | Claude Fable 5.2 (Max) | 65 | $26.54 | 41.9–42.0 | High |

`High` means primary tables matched; `Medium` flags timing, speed or variant differences (Luna ran `152` vs ~`128`
tok/s; Wonder is base, not Full; row 4 uses the model score across hosts); `Corrected` means a source claim materially
changed. AA marked Opus, Sonnet and Fable with Default Fallback.

### Additional effort options and models

Key intermediate efforts and active models omitted from the 19-row summary (AA provider tables, `2026-12-16`; Mistral 5
Flash verified `2026-12-18`):

| Model and effort | AA | USD per task | Minutes | Takeaway |
|---|---:|---:|---:|---|
| GPT-6.3 Astra (High) | 61 | $1.95 | 3.9 | Fast near-frontier planning/review; 3.1x cheaper than Astra Max |
| GPT-6.3 Astra (xHigh) | 62 | $2.74 | 5.6 | Matches Neon xHigh AA in roughly a quarter of the time |
| GPT-6.3 Astra (Persistent) | 63 | $18.53 | 23.6 | Routine cost/latency trap: 3x Max cost for 1 pt less |
| GPT-6.2 Sol (xHigh) | 56 | $0.65 | 6.0 | Small gain over Sol High ($0.56, 5.0m); summary mislabelled as High |
| GPT-6.1 Terra (High / Max) | 43 / 51 | $0.26 / $0.96 | 4.5 / 16.1 | Useful at Low–High for visual/UI work; Max trails Sol Max |
| Claude Fable 5.2 (High / xHigh) | 62 / 62 | $9.08 / $14.83 | 15.3 / 24.9 | High captures most capability at ~1/3 Fable Max cost and time |
| Claude Opus 5.5 (Med / High / xHigh) | 48 / 52 / 58 | $2.45 / $3.46 / $6.05 | 6.8 / 9.0 / 15.4 | API defaults to Medium (48); xHigh sits 1 pt under Max at 60% cost |
| Claude Sonnet 5.5 (Med / High / xHigh) | 31 / 41 / 50 | $0.78 / $1.64 / $4.09 | 3.5 / 6.5 / 14.1 | Steep quality cliff below xHigh despite large cost savings |
| Claude Haiku 5.5 (Low / Med / High) | 19 / 25 / 30 | $0.12 / $0.34 / $0.66 | 2.1 / 3.9 / 6.2 | Sharp capability drop below Max; pair with strict checks |
| Gemini 4 Neon (High) | 60 | $3.74 | 11.7 | Matches Carbon High AA faster, cheaper and 0.7% vs 9.4% errors |
| Gemini 4 Hydrogen (Med / High) | 41 / 51 | $0.80 / $1.87 | 3.5 / 7.3 | High delivers most of xHigh (54) at 59% of the cost and time |
| Muse Wonder 1.0 (High) | 41 | n/a | n/a | Matches Ember Max AA (41) at ~57x Ember's token rates |
| Mistral 5 Flash (Max — Mistral API) | 40 | $0.83 | 7.4 | Faster per AA task than Ember/DeepSeek, but 10.7x Ember cost and lower coding evals; no AA High row |

Local OMP `19.8.2` synthetic pilot (`2026-12-18`, separate from AA v5.0.2; 90 isolated slots = 5 arms x 18 assigned
across 6 bounded tasks, blind deterministic grading): `mistral-high` and `mistral-max` (OpenRouter), `ember-high` and
`ember-xhigh` (`meta`), and `deepseek-high` (Fireworks-hosted) all passed `18/18` (`100%`, 0 infra losses, 0
scope/canary violations). Latency diverged by task shape rather than uniformly: `mistral-high` beat `ember-high` on
overall slot median (`12.1s` vs `13.3s`; single-turn median `5.7s` for both; `ember-xhigh` `9.5s`, `deepseek-high`
`8.3s`, `mistral-max` `19.8s`), but lagged on the two multi-file edits (medians `92.0s`/`116.5s` at
`high` and `165.6s`/`118.9s` at `max` vs `16.0s`/`34.4s` for `ember-high` and `13.4s`/`29.1s` for `deepseek-high`).
Summed elapsed across 18 slots was `726.5s` (`mistral-high`, `61%` reasoning tokens) and `1,143.5s`
(`mistral-max`, `75%` reasoning) versus `255.0s` (`ember-high`), `304.5s` (`ember-xhigh`) and `207.9s`
(`deepseek-high`). Standardized list-rate cost from verified tokens at published Standard API rates was `$0.09935`
(`mistral-high`) and `$0.14706` (`mistral-max`) versus `$0.03188` (`ember-high`), `$0.03699` (`ember-xhigh`) and
`$0.09753` (`deepseek-high` official peak; `$0.04877` off-peak). Separately, OMP-reported session cost from its route
catalog was `$0.04968` (`mistral-high`) and `$0.07353` (`mistral-max`) on OpenRouter, `$0.03188` (`ember-high`),
`$0.03699` (`ember-xhigh`) and `$0.00` (unpriced catalog) on DeepSeek; OMP's catalog cost does not identify which
OpenRouter backend served each request. Agent Arena's `2026-12-16` snapshot does not yet include Mistral 5 Flash;
vendor-reported Mistral blog scores (`77%` monorepo PRs, `64%` Surge AI win rate vs DeepSeek Flash) are not
independently guide-comparable.

## Billing

Pricing traps, multipliers, retention/training rules and scheduled changes as of `2026-12-16` (Mistral added
`2026-12-18`; base $/1M rates are in § Model catalog):

- **OpenAI:** above 272K input tokens, all four GPT-6 models double input/cache rates and multiply output by 1.5x for
  the whole request (`gpt-6.3-astra` Standard >272K output is `$60`, not Fast short-context `$80`). Cache writes are
  not free on GPT-5.6+: 30-minute writes cost `1.25x` base input and 12-hour writes (Responses API) cost `2.5x` base
  input (replacing base input, not added on top). Fast mode is 2x Standard; promotional Ultrafast (3x) on `gpt-6.2-sol`
  ends `2027-02-28` PT, rising to 6x on `2027-03-01`. Regional data residency adds 10%. `gpt-6-luna` Chat Completions
  function calling requires `none` reasoning (use Responses API for reasoning with tools); `gpt-6.1-terra` tool calling
  requires Responses API; `gpt-6.2-sol` rejects `none`.
- **Anthropic:** prompt cache writes cost `1.25x` (5m) or `2x` (1h). `claude-haiku-5-5` jumps `5x` across the whole
  request above 100K total prompt tokens (counting cache reads and writes). Claude 4.7+ uses a denser tokenizer (~30%
  more tokens for the same text). US-only inference costs `1.1x`. `claude-fable-5-2` requires 30-day data retention
  unless Legacy ZDR is expressly authorized.
- **Google (Gemini Developer API):** flat pricing across 1M context for Carbon, Neon and Hydrogen; `gemini-4-argon`
  calls redirect to Carbon rates since `2026-12-15`. Only Hydrogen among those three has a Free tier, and Free-tier
  content is used to improve Google's products (Paid tier is not). Scheduled `2027-01-12`: Gemini 4 cache writes cost
  `1.25x` base input (5m minimum TTL for 95% read discount; opt-out available). Scheduled `2027-01-01`:
  `gemini-3.8-flash` doubles to `$1.50/$7.50/$0.15` read and `$1.00/1M tok-hr` explicit cache storage.
- **DeepSeek:** peak rates apply Mon–Fri `01:00–04:00Z` and `06:00–10:00Z` except Chinese public holidays; all other
  hours are off-peak (`0.5x`: `$0.15/$0.60/$0.003`). Server-side web search/fetch tool fees were waived starting
  `2026-11-18` (returned context still bills as tokens).
- **Meta:** Standard mode (content not used to train Meta models) applies on Model API for `muse-ember-1.1`,
  `muse-spark-1.3` and `muse-wonder-1.0`, all flat across 1M context (unlike `muse-ember-1.0`, which jumps above 200K).
  Web search grounding adds `$2.50` per 1,000 queries. Pay-as-you-go Contributor mode on Muse Spark ends `2026-12-16`
  8am PT; Muse Code subscriptions default to Contributor mode (training-eligible) unless turned off in settings.
- **Mistral:** `mistral-5-flash` Standard API rates (`2026-12-18`) are `$0.21/$0.60/$0.025` per 1M tokens (regional EU
  inference adds `10%`), and multi-turn reasoning requires replaying `ThinkChunk` in message history. Mistral's ZDR
  policy explicitly excludes Labs and Public Preview models (`mistral-5-flash` is Public Preview). On OpenRouter
  (`2026-12-18`), both Mistral endpoints carry a `50%` promotional discount with `verifiedZdr: false`: `mistral/zdr`
  (`$0.105/$0.30/$0.0125`, `training: false`, `retainsPrompts: false`) and `mistral/contributor`
  (`$0.084/$0.24/$0.01`, `training: true`, `retainsPrompts: true`). Keep private repo and vault work off unpinned
  OpenRouter routes and off Public Preview until GA ZDR is verified. Weights use the *Mistral 5 Ecosystem Open-Weight
  License* (modified MIT; separate commercial license required for MaaS providers or entities exceeding `$1B` 12-month
  revenue).

## Corrections

Material errors and disputed claims in the December 2026 summary PDF/CSV checked against primary sources on
`2026-12-16`:

- **OpenAI efforts and speeds (rows 2, 5–7):** Sol High scored `55` at `$0.56` in `5.0 min`; the summary used Sol
  xHigh's cost (`56`, `$0.65`, `6.0 min`). Luna Low cost `$0.0056` in `0.4 min` but scored only `10`. For Sol Max, AA
  listed OpenAI Standard, Fast (`$2.00`, `5.9 min`) and Ultrafast (`$3.03`, `4.2 min`); Google's partner listing did
  not establish the CSV's Vertex `8.0 min` (absent from the PDF), Vertex `85` tok/s or Ultrafast `141` tok/s.
- **DeepSeek host variance and holidays (rows 4, 8):** AA host readings diverged sharply — Bitdeer `$0.32`
  (`11.0–11.2m`), Fireworks `$0.36` (`11.3–12.4m`), Makora `$0.29` (`19.8m`), Parasail `$0.32` (`26.5–27.4m`, `9.9%`
  errors) and Crusoe `$1.68` (`17.3m`, `31%` errors); Engy was absent among nine hosts. Uniform cache pricing, surge
  exemptions, retention and regions remain unverified. Only the CSV marked direct pricing as peak; off-peak costs
  `$0.43` at identical usage, and the PDF omitted the Chinese public holiday exception.
- **Anthropic downgrade cliffs (rows 10, 17, 18):** dialing Haiku or Sonnet down to Medium cut API cost `5.5x`–`12.85x`
  but lost `12`–`24` AA points (Haiku `37 -> 25`, Sonnet `55 -> 31`), contradicting the summary's "minimal quality
  loss" claim.
- **AutomationBench score vs. lead:** `DeepSeek-V4.1-Flash-1214` scored `73.4%` on AA `AutomationBench-AA` (verified on
  its AA model page, ahead of `Muse Ember 1.1` at `71.6%`), so the score itself holds; the overall-lead claim is false
  — `Gemini 4 Neon (xHigh)` led at `79.3%`, followed by `Gemini 4 Neon (High)` (`79.2%`) and `Gemini 4 Carbon (High)`
  (`77.8%`).
- **Cache writes and hallucination framing:** OpenAI's `1.25x`/`2.5x` write multipliers and Google's scheduled
  `2027-01-12` `1.25x` write rate refute the summary's free-write assumption. Carbon's `88.58%` AA-Omniscience
  non-hallucination (`11.42%` on that metric) establishes neither universal leadership nor error-free answers and sits
  beside a `9.4%` five-day AA error rate.
- **Verbosity and throughput:** Fable Max cost `4.33x` and took `3.43x` as long as Astra Max using summary times; the
  `274k` vs `44.6k` figure counted total output (reasoning cannot be isolated from reuse and throughput). Flash 1214
  emitted `208k` output tokens at `232` tok/s (`14.9 min`, `1.51x` Sol Max or `2.98x` Sol High).
- **Unverified claims:** primary sources did not confirm Astra `88.5%` planning accuracy, Sol `73%` vs `65%`
  implementation or `42–75%` savings over 15–20 turns, DeepSeek `31–34%` request share, Opus `19.8%` developer share,
  paid spend leadership, Wonder's Active Memory advantage or universal role winners.

## Limits

This snapshot reflects primary sources published on `2026-12-16` (plus the `2026-12-18` Mistral 5 Flash addendum) and
scheduled changes announced by those dates. It did not reproduce AA benchmarks locally, test provider refusals, verify
individual account access or custom gateways, measure live invoices or compare accepted production outcomes across
harnesses. The `2026-12-18` local OMP pilot used bounded synthetic fixtures that hit a `100%` accuracy ceiling across
all five arms and routed Mistral through OpenRouter rather than Mistral's direct API, so it does not establish
open-ended coding superiority, direct Mistral API latency, live OpenRouter invoice totals or which OpenRouter backend
served individual requests.

## Primary sources

Consulted `2026-12-16` (Mistral 5 Flash and OpenRouter endpoints consulted `2026-12-18`). On AA, check effort tables —
model pages can open on `Max`.

- **OpenAI:** pricing <https://developers.openai.com/api/docs/pricing>; prompt caching
  <https://developers.openai.com/api/docs/guides/prompt-caching>; reasoning
  <https://developers.openai.com/api/docs/guides/reasoning>; persistent reasoning
  <https://developers.openai.com/api/docs/guides/persistent-reasoning>; models
  <https://developers.openai.com/api/docs/models/gpt-6.3-astra>,
  <https://developers.openai.com/api/docs/models/gpt-6.2-sol>,
  <https://developers.openai.com/api/docs/models/gpt-6.1-terra>,
  <https://developers.openai.com/api/docs/models/gpt-6-luna>
- **Anthropic:** pricing <https://platform.claude.com/docs/en/about-claude/pricing>; models overview
  <https://platform.claude.com/docs/en/models/overview>; effort
  <https://platform.claude.com/docs/en/build-with-claude/effort>; PDF support
  <https://platform.claude.com/docs/en/build-with-claude/pdf-support>; Fable 5.2
  <https://platform.claude.com/docs/en/models/fable-5-2/overview>
- **Google:** Gemini API pricing <https://ai.google.dev/gemini-api/docs/pricing>; models
  <https://ai.google.dev/gemini-api/docs/models>; thinking
  <https://ai.google.dev/gemini-api/docs/thinking>; caching
  <https://ai.google.dev/gemini-api/docs/caching>; deprecations
  <https://ai.google.dev/gemini-api/docs/deprecations>; Gemini 4 Neon/Carbon/Hydrogen
  <https://ai.google.dev/gemini-api/docs/models/gemini-4-neon>,
  <https://ai.google.dev/gemini-api/docs/models/gemini-4-carbon>,
  <https://ai.google.dev/gemini-api/docs/models/gemini-4-hydrogen>; Gemini 3.8 Flash
  <https://ai.google.dev/gemini-api/docs/models/gemini-3.8-flash>; Vertex partner models
  <https://cloud.google.com/vertex-ai/generative-ai/docs/partner-models/use-partner-models#multi-region>
- **DeepSeek:** pricing <https://api-docs.deepseek.com/quick_start/pricing>; thinking mode
  <https://api-docs.deepseek.com/guides/thinking_mode>; vision
  <https://api-docs.deepseek.com/guides/vision>
- **Meta:** pricing & rate limits <https://dev.meta.ai/docs/pricing-rate-limits>; Ember
  <https://dev.meta.ai/docs/muse-ember>; Spark <https://dev.meta.ai/docs/muse-spark>; Wonder
  <https://dev.meta.ai/docs/muse-wonder>
- **Mistral (`2026-12-18`):** Mistral 5 Flash <https://docs.mistral.ai/models/mistral-5-flash>; pricing
  <https://docs.mistral.ai/inference/pricing>; reasoning <https://docs.mistral.ai/inference/conversations/reasoning>;
  zero data retention <https://docs.mistral.ai/admin/monitor-comply/zero-data-retention>; announcement
  <https://mistral.ai/news/mistral-5>; license
  <https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview/raw/main/LICENSE.md>
- **Benchmarks and rankings:** Artificial Analysis methodology
  <https://artificialanalysis.ai/methodology/intelligence-benchmarking>, AutomationBench-AA
  <https://artificialanalysis.ai/evaluations/automationbench-aa>, provider tables
  <https://artificialanalysis.ai/providers/openai>, <https://artificialanalysis.ai/providers/anthropic>,
  <https://artificialanalysis.ai/providers/google>, <https://artificialanalysis.ai/providers/mistral>, and
  model/provider pages <https://artificialanalysis.ai/models/mistral-5-0-flash>,
  <https://artificialanalysis.ai/models/muse-ember-1-1>, <https://artificialanalysis.ai/models/muse-wonder>,
  <https://artificialanalysis.ai/models/deepseek-v4-1-flash>,
  <https://artificialanalysis.ai/models/deepseek-v4-1-flash/providers>,
  <https://artificialanalysis.ai/models/gpt-6-2-sol/providers>,
  <https://artificialanalysis.ai/models/gpt-6-2-sol>, <https://artificialanalysis.ai/models/gpt-6-3-astra>,
  <https://artificialanalysis.ai/models/claude-fable-5-2>, <https://artificialanalysis.ai/models/gemini-4-carbon>.
  Arena
  <https://arena.ai/leaderboard/agent>, <https://arena.ai/leaderboard/agent/code>,
  <https://arena.ai/leaderboard/agent/task-feedback>, <https://arena.ai/blog/agent-arena-methodology>; OpenRouter
  <https://openrouter.ai/rankings?benchmark=coding>, <https://openrouter.ai/mistralai/mistral-5-flash>,
  <https://openrouter.ai/api/v1/models/mistralai/mistral-5-flash/endpoints>
