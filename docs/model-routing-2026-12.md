# Model routing report · 16 December 2026

Volatile cross-provider snapshot verified on `2026-12-16` against primary provider docs, Artificial Analysis (AA)
provider/model tables, Arena leaderboards and OpenRouter rankings (Mistral 5 Flash Public Preview, released
`2026-12-17`, verified `2026-12-18` with a separate local OMP synthetic pilot; Gemini Helium, released `2026-12-18`,
verified the same day from public sources and rechecked `2026-12-19` on Antigravity terms and AA v5.1; Z.ai GLM-5.3,
released `2026-08-14`, and Meta Muse Glimmer 1.5, released `2026-12-18`, verified `2026-12-19` against Z.ai/Meta/Unsloth
docs, AA v5.1/provider tables, OpenRouter, HuggingFace and OpenCode Go API/docs). Use the durable
[routing guide](model-routing.md) for authority, effort-flag translation and fallback rules; `local/Laima/setup.md` owns
availability, spend and assignments.

**Headline tradeoffs.** Mid-effort frontier tiers often beat blind `max`: `gpt-6.3-astra` at Medium matched
`gpt-6.2-sol` Max in a quarter of the time, while `gpt-6.3-astra` High and `gemini-4-neon` High kept near-frontier
quality well below `max` latency. On multi-turn API builds, `gpt-6.2-sol` High ran at a quarter of Astra's base rates
(AA includes multi-turn work: `3.14M` cumulative input tokens for Sol Max). Subscription quotas and real retry loops
still outweigh API benchmark cost per task.

Jump to: [Model catalog](#model-catalog) · [Strengths, limitations and use cases](#strengths-limitations-and-use-cases)
· [Comparison](#comparison) · [Billing](#billing) · [Corrections](#corrections) · [Limits](#limits) ·
[Primary sources](#primary-sources).

## Model catalog

Verified on `2026-12-16` from primary provider docs (Mistral 5 Flash and Gemini Helium added `2026-12-18`; Z.ai
GLM-5.3 and Meta Muse Glimmer 1.5 added `2026-12-19`). Rates are Standard API USD per 1M tokens (input / output / cache
read) before cliffs, cache-write charges, fast tiers or regional surcharges (§ Billing).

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
| Google | Gemini Helium (`gemini-helium`, GA; succeeds Hydrogen) | 1M shared / 64K sync (1M bg); 512K in Antigravity | Text, image, audio, video, PDF/Office/ODF | `minimal` (API only), `low`, `medium`, `high`, `xhigh` (`high`; no `max`) | $1.50 / $7.50 / $0.075 |
| Google | Gemini 3.8 Flash (`gemini-3.8-flash`) | 1M / 64K | Text, image, video, audio, PDF | `low`, `medium`, `high` (`medium`) | $0.75 / $3.75 / $0.075 (2x `2027-01-01`) |
| DeepSeek | DeepSeek-V4.1-Flash-1214 (`deepseek-flash`, MIT open-weight) | 1M / 384K | Text, image (vision) | `none`, `low`, `high` (default), `max` (`medium`/`xhigh` -> `high`, `minimal` -> `low`, `ultra` -> `max`) | $0.30 / $1.20 / $0.006 peak (0.5x off-peak) |
| Meta | Muse Ember 1.1 (`muse-ember-1.1`) | 1M / 524K | Text, image, video, audio, PDF | `minimal`–`max` (`max`) | $0.07 / $0.35 / $0.002 |
| Meta | Muse Spark 1.3 (`muse-spark-1.3`) | 1M | Text, image, video, audio, PDF | `minimal`–`max` (`high`) | $1.25 / $4.25 / $0.15 |
| Meta | Muse Wonder 1.0 (`muse-wonder-1.0`) | 1M | Text, image, video, audio, PDF | `minimal`–`max` (`max`; `Wonder Full` is Muse Code Power/Max only, no API ID) | $4 / $20 / $0.20 |
| Meta | Muse Glimmer 1.5 (`meta-models/Muse-Glimmer-1.5-30B`, Apache 2.0 open-weight) | 1M+ | Text, image, video | `low`, `medium`, `high`, `xhigh` (`xhigh`; local self-hosted or hosted via routers) | Local ($0.30 / $1.20 / $0.04 OpenRouter) |
| Mistral | Mistral 5 Flash (`mistral-5-flash`, Public Preview, Ecosystem Open-Weight) | 1M / 256K | Text, image | `low`, `high` (default), `max` (mandatory reasoning; no `none`/`medium`/`xhigh`) | $0.21 / $0.60 / $0.025 |
| Z.ai | GLM-5.3 (`glm-5.3`, open-weight, custom `glm-5.3` license) | 1M / 128K (131K OpenCode Go; up to 944K on some routers) | Text | `low`, `high`, `max` (`max`; forced reasoning; API rejects `disabled`/`medium`/`xhigh`; Coding Plan aliases `none`/`minimal`->`low`, `medium`->`high`, `xhigh`->`max`) | $1.40 / $4.40 / $0.26 |

Note: `glm-5.3` (`2026-08-14`, `753B` FP8 MoE on the GLM-5.2 base with scaled RL post-training) is text-only.
Sibling `glm-5.3-flash` (`$0.15/$0.50/$0.03`, open-weight, multimodal text/image/video) and successor `glm-5.4`
(`$1.40/$4.40/$0.26`, proprietary Loop Transformer, multimodal text/image/PDF) share the `low`/`high`/`max`
forced-reasoning set.

Note: `gemini-4-argon` is deprecated and removed from Google AI Studio; since `2026-12-15`, API calls from existing
projects route to `gemini-4-carbon` at Carbon rates.

Note: Helium names differ by surface. Google's API, Vertex and Antigravity use `gemini-helium` (Antigravity CLI also
accepts `gemini-helium-xhigh`). OpenRouter serves
`google/gemini-helium` (canonical `google/gemini-helium-20261218`), a floating `~google/gemini-helium-latest` alias and
`google/gemini-helium:batch`. Arena lists it as `Gemini 4 Helium`. Google's model card says it is adapted from
Hydrogen, with a March 2026 knowledge cutoff. `gemini-4-hydrogen` stays available on the API and in Antigravity.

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
  - *Gemini Helium (`2026-12-18`, terms and AA v5.1 rechecked `2026-12-19`):* Hydrogen's successor at the same rates.
    On AA v5.1 it beats Hydrogen at every shared effort and finishes sooner (`253.5 tok/s`, `6.4 min` at `high`,
    `AA-Omniscience 53.8%` accuracy / `84.2%` non-hallucination — § Gemini Helium addendum). Google and Antigravity
    position it as a scoped executor or parallel subagent under a Neon or Carbon planner. Fits a
    [worker](../roles/worker.md) making scoped changes, a [fast worker](../roles/fast-worker.md) (`high`, or `medium`
    where an objective check catches misses), investigation and research (far stronger factual recall and
    non-hallucination than budget peers `Muse Ember 1.1` `25.0%` recall and `DeepSeek-V4.1-Flash` `35.8%`
    non-hallucination), long-document or media extraction, and cross-family [review](../roles/reviewer.md) of
    non-Gemini work — subject to `local/Laima/setup.md` eligibility and a same-task trial. Raise to `xhigh` only on an
    observed `high` miss: on AA it costs `1.7x` for `+5` points. Hold it off open planning, hard debugging and
    security-boundary work (Neon High/xHigh and GPT-6.3 Astra High score `57`–`59` on AA v5.1), and off review of
    Gemini-authored work (same family). Limitations: Google's capability claims are vendor-run; the independent rows
    are launch-day (AA) or pre-release (Arena); no `eu` endpoint; the Free API tier trains Google products; no explicit
    caching; Antigravity caps context at 512K and shares the same Gemini quota bucket as Neon; `minimal` is API-only.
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
  - *GLM-5.3 (`2026-12-19` addendum):* text-only `753B` open-weight MoE post-trained for long-horizon software
    engineering and white-box vulnerability discovery (`AA-Omniscience 32.3%` accuracy / `61.1%` non-hallucination at
    `max`; `AA-LCR 79.7%`; `0%` Z.ai API error rate). Shines as an independent cross-family
    [reviewer](../roles/reviewer.md), structured code/security auditor or cross-family
    [advisor](../roles/advisor.md) at `high` (raised `max`) alongside Google, Anthropic, Meta or DeepSeek authors —
    where its non-hallucination balance beats `Muse Ember 1.1`'s weak recall (`25.0%`) and
    `DeepSeek-V4.1-Flash-1214`'s low non-hallucination (`35.8%`). On a curated flat-rate subscription lane with EU/US
    ZDR (such as OpenCode Go's `$200/mo` allowance denominator on the `$10` plan), it also fits routine/scoped
    text-only builds, investigations and 1-wave fallback [lead](../roles/lead.md) duty when frontier pools are short.
    Limitations: at direct list rates (`$1.40/$4.40/$0.26`), it costs `12.6x`–`20x` Ember (`130x` on cache read) and
    `3.7x`–`4.7x` DeepSeek Flash peak while trailing both on AA coding (`Terminal-Bench 4.1 40.9%` vs `54.0%`/`53.0%`;
    `FrontierCode 2.0 21.6%` vs `29.7%`/`28.4%`) and running `~2.5x` slower (`93.2 tok/s` vs `233`–`245 tok/s`). Its
    `$0.26/M` cached-read rate also amplifies shared-subscription burn over long multi-turn loops (`22x`–`43x` higher
    Go allowance burn per cached token than DeepSeek Flash). Hold it off multimodal/UI work (text-only), off `low`
    effort for audits/reviews (non-hallucination falls `61.1% -> 36.8%`, `FrontierCode 2.0` falls `21.6% -> 12.7%`),
    off frontier architecture or multi-wave orchestration where `Gemini 4 Neon`, `Claude Opus 5.5` or `GPT-6.3 Astra`
    are available, and off unverified cheap third-party FP4 routers (§ GLM-5.3 addendum).
- **Local self-hosted open-weight models (privacy-first and batch lanes):**
  - *Muse Glimmer 1.5 (`2026-12-18`, verified `2026-12-19`):* Meta's `29.6B` dense Apache 2.0 model with a `~1.8B`
    ViT-G/14 perception encoder (text, image, video, `1M+` native context, 3:1 local SWA-2048/global hybrid attention
    with GQA 16:1, `low`/`medium`/`high`/`xhigh` defaulting to `xhigh`, paired `NVFP4`/`INT4` QAD weights and
    `DFlash-2` speculative drafter). On same-day AA v5.1 (`xhigh`), it leads `Qwen4-35B-A3B (xhigh)` sharply across
    coding and long-context evals (`AA v5.1 31` vs `24`, `Terminal-Bench 4.1 34.8%` vs `21.2%`, `FrontierCode 2.0
    26.2%` vs `16.1%`, `MLCR-AA 23.3%` vs `5.6%`) while emitting `3.7x` fewer output tokens per task (`74.5k` vs
    `279k`). Limitations: as a dense 30B model, decode speed collapses if weights spill into host RAM — on 16 GB GPUs,
    only 2-bit/3-bit quants (`UD-Q2_K_XL` `12.44 GB`, `UD-Q3_K_XL` `14.12 GB`) fit comfortably inside VRAM alongside KV
    cache (4-bit `UD-Q4_K_XL` `15.69 GB` / `NVFP4` `16.36 GB` need >16 GB VRAM — Unsloth: `17 GB+`, Meta: `24/32 GB`
    target — or spill layers), whereas `Qwen4-35B-A3B` (~3B active MoE) degrades far more gracefully with RAM spill.
    Still trails cloud budget/frontier tiers and has low `AA-Omniscience` accuracy (`20.9%` / `66.1%`
    non-hallucination), so keep verification on tools and primary files (§ Local open-weight addendum).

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

### Gemini Helium addendum

Public sources only, `2026-12-18`; nothing was run locally. AA moved to Intelligence Index v5.1 in December 2026
(FrontierPhysics replaced CritPt v2; AutomationBench-AA 1.5; GDP.pdf v1.1), so the rows below cannot be compared
with the v5.0.2 rows above: Gemini 4 Neon xHigh reads `59` here and `62` above. All rows are same-day v5.1 readings
from AA provider tables:

| Model and effort | AA v5.1 | USD per task | Minutes |
|---|---:|---:|---:|
| Gemini Helium (xHigh) | 55 | $3.80 | 11.0 |
| Gemini Helium (High, API default) | 50 | $2.28 | 6.4 |
| Gemini Helium (Medium) | 40 | $0.91 | 2.9 |
| Gemini Helium (Low) | 25 | $0.21 | 1.1 |
| Gemini Helium (Minimal) | 21 | $0.15 | 0.8 |
| Gemini 4 Hydrogen (xHigh / High / Medium / Low) | 50 / 47 / 36 / 22 | $3.61 / $2.17 / $0.90 / $0.41 | 15.0 / 8.6 / 4.1 / 1.5 |
| Gemini 4 Neon (xHigh / High / Medium) | 59 / 57 / 51 | $7.52 / $4.39 / $2.18 | 21.5 / 13.7 / 7.5 |
| GPT-6.3 Astra (High / Medium) | 58 / 54 | $2.39 / $1.20 | 4.9 / 2.9 |
| GPT-6.2 Sol (High / Medium) | 51 / 48 | $0.65 / $0.47 | 6.3 / 4.5 |
| DeepSeek V4.1 Flash 1214 (Max, DeepSeek API) | 38 | $0.97 | 16.8 |
| Muse Ember 1.1 (Max) | 37 | $0.0882 | 8.2 |
| Mistral 5 Flash (Max) | 37 | $0.99 | 9.8 |

- **Against Hydrogen:** Helium High matches Hydrogen xHigh (`50`) at 63% of the cost and 43% of the time, and it
  scores higher at each shared effort. That bears out, on AA, Google's claim that the default matches Hydrogen's top
  score. Helium had `0.0%` AA errors (Hydrogen `2.3%`–`3.9%`), but only over launch-day runs.
- **Against other families:** on AA alone, Helium is not the cheapest route to a given score. Sol High (`51`) costs
  29% of Helium High per task. Astra Medium (`54`) beats Helium High on score, cost and time. Helium's case rests on
  reach rather than AA value: native audio, video and Office input, Google-hosted harnesses (Antigravity plan
  quota) and Gemini pricing. At xHigh, AA rates it very verbose (`166k` output tokens per task against a `64.2k`
  median), with a `25.2s` time to first answer token.
- **Arena (pre-release):** the Agent Arena snapshot of `2026-12-17` (`8,072` sessions) lists `Gemini 4 Helium
  (xHigh)` at `1,284 ±23` (#8, rank spread 5–13; P50 `$1.17`, `3.7 min`). That is within its interval of Hydrogen
  xHigh (`1,265`, `$1.51`, `6.8 min`) and Opus 5.5 High (`1,283`). Task Outcome reads `1,362` against Hydrogen's
  `1,342`, and Code Arena WebDev `1,755` (#9).
- **Vendor-reported only (Google model card, not reproduced):** SWE-sweep `9.1%` (mini-SWE) and `18.9%`
  (Antigravity CLI, parallel subagents), Terminal-Bench 4.1 `60.0%` (cheating-adjusted), AutomationBench v1.5 `52.0%`
  Pass^5, GraphWalks 256K–1M `86.8%`, live-coding cost `-20%` to `-30%` at Medium. Use these as leads only.

Route availability, from public docs only (account access was not checked):

- **Antigravity (agy):** Google's blog and the Antigravity docs say Helium is rolling out to all plans, Gemini for
  business included, across the app, the CLI and the IDE extensions. It is the default model for Free, Google AI
  Plus and Pro trial accounts. Its levels are `low`–`xhigh` (default `high`; `minimal` is API-only), selected in the
  CLI with `--model gemini-helium` plus `--effort`, or with `--model gemini-helium-xhigh`. Context is up to 512K.
  On Pro and Ultra it can serve as the Orchestrator executor; Enterprise Orchestrator pairs only Carbon with
  Hydrogen. A catalog cached before the rollout reached an account can still omit Helium, so recheck `agy models`
  before relying on the route.
- **Cursor:** Cursor is now Grok Build (SpaceXSI), and `cursor.com/docs/models` redirects to the Grok Build docs.
  Their models and pricing page lists Gemini Helium as a third-party model at API list price (`$1.50/$7.50`, cache
  read `$0.075`, no cache-write charge, US data residency). It is available on Premium, Super and Ultra from
  prepaid credit, and on Teams and Enterprise at list price plus the Grok Build Token Rate; Free and Plus do not get
  it. It is outside the included usage pool, so every request is paid. Legacy plans (Pro, Pro+, Ultra, Start) are
  not addressed. No changelog entry was found, and the x.ai changelog returned 403.
- **OpenRouter:** Google AI Studio and Vertex serve it at Standard `$1.50/$7.50/$0.075`, AI Studio Flex at
  `$0.75/$3.75`, Priority at `$2.70/$13.50`, and US-regional Vertex at `$1.65/$8.25`. EU in-region routing is not
  available. OpenRouter lists a 65,536-token completion cap and a `medium` default effort; Google's default is
  `high`, so pass the effort explicitly.

### GLM-5.3 addendum

Verified `2026-12-19` against Z.ai official docs, AA provider/model tables (Intelligence Index v5.1 era), OpenCode Go
live API/docs, OpenRouter endpoints and HuggingFace `zai-org/GLM-5.3`. AA v5.1 leaves `GLM-5.3`'s composite
`Intelligence Index`, `costPerTask` and `timePerTask` blank (`n/a`) because AA has not run `AutomationBench-AA` or
`GDP.pdf v1.1` on it, and AA publishes no `high` effort row for `GLM-5.3` (in AA's earlier `2026-12-10` v5.0.2
snapshot, not comparable with v5.1, `GLM-5.3` scored `32` max / `23` low). All rows below are same-day `2026-12-19`
AA v5.1 evaluation readings from AA provider tables:

| Model and effort | AA v5.1 | TB 4.1 | FrontierCode 2.0 | AA-Briefcase | Omniscience (Acc / Non-Halluc) | Speed (tok/s) | TTFAT |
|---|---:|---:|---:|---:|---|---:|---:|
| GLM-5.3 (max, Z.ai) | n/a | 40.9% | 21.6% | 1493.5 | 32.3% / 61.1% | 93.2 | 38.3s |
| GLM-5.3 (low, Z.ai) | n/a | 34.8% | 12.7% | 1187.7 | 31.9% / 36.8% | 87.3 | 5.3s |
| GLM-5.3-Flash (max, Z.ai) | 26 | 32.8% | 17.2% | 1445.6 | 28.2% / 61.7% | 62.0 | 73.6s |
| GLM-5.4 (max, Z.ai) | 37 | 46.5% | 28.2% | 1652.8 | 26.0% / 88.1% | 95.5 | 32.1s |
| Muse Ember 1.1 (max, Meta) | 37 | 54.0% | 29.7% | 1568.3 | 25.0% / 75.8% | 244.9 | 13.4s |
| DeepSeek V4.1 Flash 1214 (max, DS) | 38 | 53.0% | 28.4% | 1633.8 | 38.8% / 35.8% | 233.1 | 25.6s |
| Gemini Helium (high, Google) | 50 | 58.1% | 37.1% | 1652.5 | 53.8% / 84.2% | 253.5 | 12.8s |
| Gemini 4 Neon (high, Google) | 57 | 63.6% | 43.3% | 1626.8 | 59.4% / 86.1% | 121.2 | 26.9s |
| Claude Opus 5.5 (high, Anthropic) | 48 | 56.1% | 35.9% | 1674.9 | 64.8% / 36.1% | 108.0 | 24.3s |

- **Effort cliff (`low` vs `max`):** dropping `GLM-5.3` to `low` trims TTFAT (`38.3s -> 5.3s`) but cuts
  `FrontierCode 2.0` (`21.6% -> 12.7%`), `AA-Briefcase` (`1493.5 -> 1187.7`) and `AA-Omniscience` non-hallucination
  (`61.1% -> 36.8%`, net Omniscience `+6.0 -> -11.2`). Reserve `low` for trivial formatting or non-critical drafts;
  run code reviews, audits and builds at `high` (and raise to `max` rather than nonexistent `xhigh`).
- **Against coding/throughput peers:** `Muse Ember 1.1` and `DeepSeek V4.1 Flash 1214` beat `GLM-5.3 (max)` by
  `12`–`13` pts on `Terminal-Bench 4.1` and `7`–`8` pts on `FrontierCode 2.0` at `2.5x`–`2.6x` output speed, and both
  support vision while `GLM-5.3` is text-only. `GLM-5.3`'s advantage is cross-family review diversity, stronger
  factual-vs-hallucination balance than either budget peer (`32.3% / 61.1%` vs Ember `25.0%` recall and DeepSeek
  `35.8%` non-hallucination), and security/vulnerability audit post-training — plus curated EU/US ZDR availability on
  OpenCode Go without a regional Global toggle.
- **Against `GLM-5.4`:** `GLM-5.4 (max)` improves coding (`46.5%` TB 4.1, `28.2%` FC 2.0, `88.1%` non-hallucination)
  and adds image/PDF input at the same direct API list price (`$1.40/$4.40/$0.26`), but on OpenCode Go `glm-5.4`
  carries a `$15/mo` denominator versus `glm-5.3`'s `$200/mo` on the base Go plan — `13.3x` faster shared-allowance
  burn per token (`6.7x` on Go Plus `$400/$60`; `10.25x` on Go Teams `$205/$20`).
- **Vendor-reported only (Z.ai docs, not independently reproduced):** Z.ai Code Bench `34.5%` at `max` (~75K output
  tokens/task, vs `23.4%` at ~96K for GLM-5.2) and `31.4%` at `high` (~50K output tokens/task, vs `29.5%` at ~120K for
  Claude Opus 4.8); Terminal-Bench 3.0 `28.3`, DeepSWE v1.1 `66.9`, Agents' Last Exam `28.5`; CyberGym `84.5%`,
  ExploitBench `54.4%`, ExploitGym `105` tasks in 2h / `130` in 6h. Treat as directional leads, not guide-comparable
  with AA v5.1.
- **Third-party serving-stack variance (AA `/models/glm-5-3/providers`, `2026-12-19`, 27 hosts):** endpoint accuracy
  and reliability diverge sharply across hosts serving the same weights. High-fidelity hosts matching reference
  weights with `0%` AA error rate include `Nebius (FP4)` (`99.3%`, `194 tok/s`), `Supernova (FP4)` (`99.2%`, `175
  tok/s`), `Modal` (`99.1%`, `124 tok/s`), `Z.ai` (`98.5%`, `93 tok/s`), `Fireworks (FAST)` (`98.5%`, `219 tok/s`)
  and `Fireworks` (`97.1%`, `137 tok/s`). Degraded or error-prone hosts include `Scaleway` (`67.2%`), `LithosAI (FP4
  ULTRA CHAT)` (`73.3%`), `FriendliAI` (`76.6%`), `Wafer` (`95.4%`, `5.1%` errors) and `Parasail` (`99.1%`, `21.2%`
  error rate). Do not switch to cheap unpinned OpenRouter FP4 endpoints on $/1M alone.
- **OpenCode Go lane economics (`2026-12-19` live `/inference/go/v1/models` + docs):** OpenCode Go (`$10/mo`, `$40`
  Go Plus, `$20/member` Go Teams) shares one allowance across paid models (`20%` per 5h, `50%` weekly Mon 00:00 UTC),
  converting list spend via each model's `monthly_usage` denominator (`% burned = list $ / denominator`). `glm-5.3`
  receives Go's highest denominator (`$200/mo` on the base Go plan -> `~45.5M` output-equiv or `~769M` cached-read
  equiv per 100% monthly allowance, `0.05x` list; `$400` on Go Plus, `$205` on Go Teams) and exposes `tools.choice:
  ["auto"]` only (no forced `required`/`function` tool choice on Go). However, because `glm-5.3`'s list cache-read
  rate (`$0.26/M`) is `43x`–`87x` higher than `deepseek-v4.1-flash` (`$0.003/M` off-peak, `$0.006/M` peak on a
  `$100/mo` base Go denominator), `glm-5.3` burns `22x`–`43x` more Go allowance per cached-read token and `1.8x`–`3.7x`
  more per output token than DeepSeek Flash across plans. Keep `glm-5.3` on focused reviews, audits and scoped text
  builds rather than >50-turn cache-heavy loops.

### Local open-weight addendum (Muse Glimmer 1.5 vs. Qwen4-35B-A3B)

Verified `2026-12-19` from Meta and Unsloth HuggingFace model cards, Unsloth hardware sizing docs, OpenRouter catalog
and same-day AA v5.1 model pages (not comparable with v5.0.2 rows above):

| Model and effort | Arch / License | AA v5.1 | TB 4.1 | FC 2.0 | AutoBench | MLCR-AA | Omniscience (Acc / Non-Halluc) | AA Out tok/task |
|---|---|---:|---:|---:|---:|---:|---|---:|
| Muse Glimmer 1.5 (xhigh) | 29.6B dense / Apache 2.0 | 31 | 34.8% | 26.2% | 54.7% | 23.3% | 20.9% / 66.1% | 74.5k |
| Qwen4-35B-A3B (xhigh) | 35B/3B MoE / Apache 2.0 | 24 | 21.2% | 16.1% | 49.1% | 5.6% | 18.9% / 79.6% | 279k |

- **Hardware fit on 16 GB vs. 24 GB+ GPUs:** `Muse Glimmer 1.5` uses 3:1 sliding-window (`2048`) / global attention
  with 16:1 GQA (keeping KV cache compact) and ships Unsloth GGUFs at `12.44 GB` (`UD-Q2_K_XL`), `14.12 GB`
  (`UD-Q3_K_XL`), `15.69 GB` (`UD-Q4_K_XL`), `16.36 GB` (`NVFP4`), plus optional `mmproj` (`1.66`–`3.85 GB`) and
  `DFlash-2` drafter (`1.88`–`5.56 GB`). On 24 GB+ GPUs or 32 GB+ unified-memory systems, 4-bit `UD-Q4_K_XL` / `NVFP4`
  fits all-GPU; on 16 GB GPUs, benchmark `UD-Q3_K_XL` and `UD-Q2_K_XL` locally before replacing a 3B-active MoE like
  `Qwen4-35B-A3B` (which tolerates host-RAM spill for very long contexts). Multimodal `mmproj` requires a compatible
  `llama.cpp` build (`PR #35153`).
- **Vendor-reported only (Meta card, not reproduced locally):** DeepSWE v1.1 `74.1` (vs `63.0` Qwen4-35B-A3B), OSWorld
  v2.1 `32.1` (vs `17.2`), Siren AgentDojo attack pass@5 `1.3%` (vs `6.5%`), NVFP4 `1.3%` vs INT4 `2.0%` average
  quantization loss vs BF16, Unsloth RTX 5090 throughput `~170 tok/s`. Treat as directional until measured on target
  hardware and quantization.

## Billing

Pricing traps, multipliers, retention/training rules and scheduled changes as of `2026-12-16` (Mistral and Gemini
Helium added `2026-12-18`; Z.ai GLM-5.3, Antigravity terms and Meta Muse Glimmer 1.5 added `2026-12-19`; base $/1M
rates are in § Model catalog):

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
- **Google: Gemini Helium (`2026-12-18`):** Standard `$1.50/$7.50/$0.075` applies flat across 1M, and output
  includes thinking tokens. Batch and Flex run at half price (`$0.75/$3.75/$0.0375`) and Priority at `1.8x`
  (`$2.70/$13.50/$0.135`). The Free API tier exists and its content is used to improve Google's products (Paid is
  not). Caching is implicit only (4,096-token minimum, 95% read discount); explicit caching is unsupported, and the
  docs do not say whether the scheduled `2027-01-12` Gemini 4 cache-write charge covers Helium. Search grounding is
  free for 5,000 requests a month (shared across Gemini 3+), then `$14` per 1,000. Vertex serves `global` and `us`
  only (no `eu` or DRZ); grounding has no data residency. Under the Google Antigravity Additional Terms of Service and
  FAQ (rechecked `2026-12-19`), individual consumer plans (Free, Plus, Pro and Ultra) allow Google and its staff to
  collect, review and use Interactions to improve Google products and ML by default (warning against submitting
  confidential information) unless **Telemetry** is toggled off in Settings; even with Telemetry off, Google still uses
  data to provide the service, process feedback and keep Antigravity safe (not ZDR), whereas Team plans (Terms) and
  Workspace pay-as-you-go (Plans page) disable training by default. OpenRouter says public Google AI Studio and Vertex
  endpoints do not train on prompts sent with OpenRouter credentials, but AI Studio may retain prompts and Vertex
  retention varies by endpoint. ZDR for Helium was not confirmed on either.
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
- **Z.ai (`GLM-5.3`, verified `2026-12-19`):** direct Standard API rates are `$1.40/$4.40/$0.26` per 1M tokens
  (81.4% implicit cache-read discount; cache storage is listed as Limited-time Free; Z.ai built-in Web Search adds
  `$0.01/use`). Reasoning is mandatory (`thinking.type: "disabled"` errors on API); API accepts only `low`, `high`
  and `max` (default `max`), while Z.ai Coding Plan endpoints alias `none`/`minimal` to `low`, `medium` to `high` and
  `xhigh` to `max` (Coding Plan also charges 50% points off-peak and on weekends). Interleaved thinking between tool
  calls is on by default, and Preserved Thinking (`thinking.clear_thinking: false`) defaults on for Coding Plan but
  off for standard API — callers enabling it must return unmodified `reasoning_content` blocks or risk quality and
  cache-hit loss. Z.ai API Services are Business Services governed by the Z.ai API DPA (generally processed in
  Singapore; API inputs/outputs are not used to train models except for abuse, safety or user-submitted
  troubleshooting, and ZDR requires a separate written agreement). On OpenCode Go (`2026-12-19` live `/v1/models` and
  docs), `opencode-go/glm-5.3` carries `zdr: true`, `0 days` retention, `training: false` and default `Europe & United
  States` regions (`limited_regions: false`), avoiding DeepSeek's Global region setting and monthly ZDR renewal. On
  OpenRouter (`53` endpoints, `$0.07`–`$2.10` input, FP4/NVFP4/FP8), quantization, completion caps, accuracy and data
  terms vary widely — keep private code off unverified or `-contributor`/`:free` endpoints. Open weights
  (`zai-org/GLM-5.3`, `753B` FP8 MoE) carry a custom `glm-5.3` license (not MIT/Apache).
- **Local open-weight (`Muse Glimmer 1.5`, verified `2026-12-19`):** released under Apache 2.0 (plus Meta's Muse
  Glimmer 1.5 Usage Policy) for zero-marginal-cost local self-hosting via `llama.cpp`, Unsloth Desktop or Meta's
  `muse-inference`. Hosted OpenRouter API (`meta/muse-glimmer-1.5`, 1M ctx) lists `$0.30/$1.20/$0.04` per 1M tokens —
  4.3x `muse-ember-1.1`'s direct input rate, so Glimmer 1.5's primary value is local self-hosting rather than paid
  cloud API calls.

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
- **Gemini Helium launch sources (`2026-12-18`):** sources disagree on output limits. The model card says `128K`
  default synchronous output, while the API and Vertex docs say `65,536` per request (up to 1M with background long
  decode). Default effort also differs: `high` per Google and AA, `medium` per OpenRouter's catalog. Google's blog
  puts Helium's Agent Arena median at `$1.25` per task, 17% below Hydrogen, with 43% less median time. Arena's
  `2026-12-17` page shows `$1.17` against `$1.51` (23% below) and `3.7` against `6.8 min` (46% less). Google's AA
  v5.1 figures (`55` xHigh vs Hydrogen `50`) match AA's own table.
- **Unverified claims:** primary sources did not confirm Astra `88.5%` planning accuracy, Sol `73%` vs `65%`
  implementation or `42–75%` savings over 15–20 turns, DeepSeek `31–34%` request share, Opus `19.8%` developer share,
  paid spend leadership, Wonder's Active Memory advantage or universal role winners.

## Limits

This snapshot reflects primary sources published on `2026-12-16` (plus the `2026-12-18` Mistral 5 Flash and Gemini
Helium addenda and `2026-12-19` Z.ai GLM-5.3, Antigravity terms and Muse Glimmer 1.5 updates) and scheduled changes
announced by those dates. It did not reproduce AA benchmarks locally, test provider refusals, verify individual account
access or custom gateways, measure live invoices or compare accepted production outcomes across harnesses. The
`2026-12-18` local OMP pilot used bounded synthetic fixtures that hit a `100%` accuracy ceiling across all five arms
and routed Mistral through OpenRouter rather than Mistral's direct API, so it does not establish open-ended coding
superiority, direct Mistral API latency, live OpenRouter invoice totals or which OpenRouter backend served individual
requests. The Gemini Helium addendum is desk research (`2026-12-18`, terms/AA rechecked `2026-12-19`): AA and Arena
rows reflect launch-day or pre-release runs and can still move; account-level settings (such as verifying Telemetry is
toggled off on individual Antigravity accounts) and quality on real workspace tasks remain to be verified per setup.
For `GLM-5.3` (`2026-12-19`), AA publishes no `high` effort row and no AA v5.1 composite Intelligence Index,
cost-per-task or time-per-task because `AutomationBench-AA` and `GDP.pdf v1.1` were not run on it; Z.ai's Code Bench
and cyber scores are vendor-reported only; Z.ai's implicit cache TTL is undocumented; and OpenCode Go does not disclose
which underlying serving host or quantization serves `opencode-go/glm-5.3`. For `Muse Glimmer 1.5` (`2026-12-19`),
local quantized throughput, VRAM spill thresholds and harness tool-calling reliability on 16 GB consumer GPUs remain to
be benchmarked on target hardware.

## Primary sources

Consulted `2026-12-16` (Mistral 5 Flash, Gemini Helium and OpenRouter endpoints consulted `2026-12-18`; Z.ai GLM-5.3
and OpenCode Go consulted `2026-12-19`). On AA, check effort tables — model pages can open on `Max`.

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
- **Gemini Helium (`2026-12-18`; terms rechecked `2026-12-19`):** announcement
  <https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/>; model card
  <https://deepmind.google/models/model-cards/gemini-helium/>; Gemini API model page and migration guide
  <https://aistudio.google.com/docs/models/gemini-helium> (redirected from `ai.google.dev`),
  <https://aistudio.google.com/docs/whats-new-gemini-helium.md>; Vertex guide
  <https://docs.cloud.google.com/gemini/platform/models/guides/gemini-helium>; Antigravity
  <https://antigravity.google/blog/gemini-helium-in-google-antigravity/>, <https://antigravity.google/docs/models/>,
  <https://antigravity.google/docs/plans/>, <https://antigravity.google/terms>,
  <https://antigravity.google/docs/faq>; Cursor / Grok Build
  <https://docs.grok.com/build/agents-window/models-and-pricing> (redirected from <https://cursor.com/docs/models>);
  OpenRouter <https://openrouter.ai/google/gemini-helium>,
  <https://openrouter.ai/api/v1/models/google/gemini-helium/endpoints>,
  <https://openrouter.ai/provider/google-ai-studio>, <https://openrouter.ai/provider/google-vertex>; AA
  <https://artificialanalysis.ai/models/gemini-helium>, provider tables for google, openai, meta, deepseek and
  mistral, methodology version history; Arena <https://arena.ai/leaderboard/agent>,
  <https://arena.ai/leaderboard/agent/models/gemini-4-helium-xhigh-u26j>,
  <https://arena.ai/leaderboard/code/webdev>
- **Z.ai (`GLM-5.3`, `2026-12-19`):** model overview <https://docs.z.ai/guides/llm/glm-5.3>; `GLM-5.4` comparison
  <https://docs.z.ai/guides/llm/glm-5.4>; pricing <https://docs.z.ai/guides/overview/pricing>; thinking mode
  <https://docs.z.ai/guides/capabilities/thinking-mode>; deep thinking <https://docs.z.ai/guides/capabilities/thinking>;
  context caching <https://docs.z.ai/guides/capabilities/cache>; privacy policy & API DPA
  <https://docs.z.ai/legal-agreement/privacy-policy>; weights metadata
  <https://huggingface.co/api/models/zai-org/GLM-5.3>; OpenCode Go docs <https://opencode.ai/docs/console/go/> and live
  model catalog <https://opencode.ai/inference/go/v1/models>; OpenRouter endpoints
  <https://openrouter.ai/api/v1/models/z-ai/glm-5.3/endpoints>; AA provider & host accuracy tables
  <https://artificialanalysis.ai/providers/zai>, <https://artificialanalysis.ai/models/glm-5-3>,
  <https://artificialanalysis.ai/models/glm-5-3/providers>
- **Local open-weight (`Muse Glimmer 1.5` and `Qwen4-35B-A3B`, `2026-12-19`):** Meta model card
  <https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B>; Unsloth GGUF repo
  <https://huggingface.co/unsloth/Muse-Glimmer-1.5-30B-GGUF> and local run/sizing guide
  <https://unsloth.ai/docs/models/muse-glimmer>; `llama.cpp` multimodal PR
  <https://github.com/ggml-org/llama.cpp/pull/35153>; OpenRouter catalog <https://openrouter.ai/api/v1/models>; AA
  model pages <https://artificialanalysis.ai/models/muse-glimmer-1-5> and
  <https://artificialanalysis.ai/models/qwen4-35b-a3b>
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
