# Model routing report · December 2026

Prices, limits, scores and data terms, checked `2026-12-16` to `2026-12-26` against provider docs, public catalogs,
Artificial Analysis (AA v5.1.1), Vals AI (v2.3), `tbench.ai`, OpenRouter, OpenCode Go and `models.dev`. *(secondary)*
marks a fact whose primary page was not reachable. [model-routing.md](model-routing.md) holds the rules, and
`local/Laima/setup.md` decides which routes are eligible.

Each model has one block, headed by its API ID and any alias; [model-routing.md](model-routing.md#decision-order) step 3
shows how to print one. Terms that hold for a whole provider or router are in [Provider and router
terms](#provider-and-router-terms).

## Reading the scores

- **Specs** give effort levels, then USD per 1M tokens as input / output / cache read, before long-context, cache-write
  and fast-tier surcharges.
- **AA:** the composite. Knowledge work 25% (`AA-Briefcase v1.1` 15, `AutomationBench-AA v1.5` 5, `GDP.pdf v1.1` 5),
  coding 25% (FC 15, TB 10), science 25% (`Terminal-Bench-Science 0.1` 15, `FrontierPhysics` 10), general 25%
  (Omniscience 10 for accuracy and 5 for non-hallucination, `HLE-Diamond` 10). Do not compare it with v5.0.2.
- **TB:** Terminal-Bench 4.1, percent of tasks passed. **FC:** FrontierCode-AA 2.0, percent of 132 PRs a maintainer
  would merge (not function calling). **Omni:** Omniscience accuracy / non-hallucination, percent; unverified research
  and review need the second. **$/task** and **Min:** mean cost and minutes per AA task.
- **Elsewhere:** MLCR is long-context synthesis, VIALS scientific images, Vals a separate index, and `tbench.ai` TB 4.1
  over 330 trials in the named harness.
- **Blind spots:** science and Briefcase make up 70–78% of $/task, coding only 20–27%. AA combines the eval's token
  counts with live cache-hit rates. Claude 5.x runs include safeguard fallbacks. Text-only models lose points on
  HLE-Diamond's 272 image items.
- Compare at the effort that will run. Do not rank by AA per dollar or per minute: a tiny cost hides a low score.

## Comparison

One row per model, at the effort it is most likely to run. Its block has the others.

| Model | Effort | AA | TB | FC | Omni | $/task | Min | Use |
|-|-|-|-|-|-|-|-|-|
| `claude-opus-5-6` | high | 61.2 | 67.7 | 53.2 | 74.9 / 65.3 | 2.20 | 6.1 | Default for engineering and review |
| `claude-fable-5-2` | high | 58.1 | 60.1 | 49.1 | 77.2 / 42.0 | 11.00 | 18.8 | Planning and review at a premium |
| `gpt-6.3-astra` | high | 57.6 | 64.1 | 45.0 | 62.8 / 47.0 | 2.39 | 5.6 | Planning, hard debugging, review |
| `gemini-4-neon` | high | 56.8 | 63.6 | 43.3 | 59.4 / 86.1 | 4.36 | 13.7 | Planning, review, native media |
| `claude-sonnet-5-6` | high | 54.3 | 57.1 | 52.4 | 70.6 / 60.8 | 1.42 | 5.9 | Scoped builds, ZDR lanes |
| `claude-opus-5-5` | xhigh | 53.6 | 59.6 | 44.2 | — | 7.40 | 18.3 | Strict ZDR, knowledge work |
| `gemini-4-carbon` | medium | 53.5 | 61.6 | 39.5 | 48.9 / 95.8 | 7.45 | 22.5 | Fewest false claims |
| `gemini-helium` | high | 50.1 | 58.6 | 37.1 | 53.8 / 84.2 | 2.25 | 7.4 | Research, media, scoped builds |
| `gpt-6.2-sol` | medium | 47.9 | 53.5 | 41.4 | 59.2 / 38.9 | 0.47 | 4.3 | Everyday builds at low cost |
| `gemini-4-hydrogen` | high | 47.3 | 56.1 | 36.3 | 48.2 / 91.3 | 2.19 | 8.5 | Superseded by Helium |
| `claude-sonnet-5-5` | xhigh | 46.4 | 56.6 | 35.6 | — | 4.94 | 17.6 | Same exceptions as Opus 5.5 |
| `kimi-k3.2-flash` | max | 43.7 | 58.6 | 30.3 | 35.8 / 69.2 | 1.64 | — | Promising, still unproven |
| `MiniMax-M4` | max | 43.4 | 58.6 | 32.9 | 41.0 / 58.4 | 1.80 | 34.2 | Bounded work, `max` only |
| `kimi-k3.1-pro` | max | 43.2 | 69.2 | 25.5 | 48.9 / 62.7 | 4.55 | 40.7 | Bounded third-family work |
| `ling-3-3-flash` | default | 41.1 | 61.1 | 23.9 | 34.0 / 79.2 | — | — | Watch |
| `muse-wonder-1.0` | max | 40.3 | 53.5 | 27.9 | 38.0 / 79.1 | 8.32 | 11.3 | Recall where Ember falls short |
| `deepseek-v4.1-flash` | max | 39.6 | 55.6 | 28.4 | 38.8 / 35.8 | 1.17 | 22.9 | Cheap work with runnable checks |
| `qwen4-max` | xhigh | 39.4 | 49.5 | 26.5 | 43.7 / 71.6 | 3.65 | 24.5 | Enterprise operations |
| `gpt-6.1-terra` | high | 37.9 | 42.9 | 37.5 | 47.3 / 63.0 | 0.31 | 5.5 | Visual and UI drafting |
| `subq-savant-1.5` | max | 37.5 | 47.0 | 31.9 | 39.8 / 36.2 | 0.92 | 31.3 | Skip |
| `muse-ember-1.1` | max | 37.4 | 54.0 | 29.7 | 25.0 / 75.8 | 0.093 | 6.8 | Cheapest bounded work |
| `glm-5.4` | max | 37.2 | 46.5 | 28.2 | 26.0 / 88.1 | 6.57 | 15.8 | Small PDF jobs, few false claims |
| `mistral-5-flash` | max | 36.7 | 44.4 | 24.9 | 36.7 / 54.9 | 0.97 | 14.6 | No clear lead |
| `step-5` | default | 36.6 | 45.5 | 25.1 | 50.1 / 63.9 | 1.90 | 6.4 | Niche: recall |
| `amazon-ergo-1.0` | default | 35.1 | 50.0 | 28.8 | 34.0 / 77.4 | 2.15 | 9.9 | Fast, text only |
| `grok-4.7` | high | 33.7 | 25.8 | 27.5 | — | 13.13 | 25.2 | Skip |
| Tencent Hy4 | high | 32.2 | 37.9 | 31.2 | 50.0 / 10.9 | 1.19 | 15.1 | Skip |
| `Muse-Glimmer-1.5-30B` | xhigh | 31.0 | 34.8 | 26.2 | 20.9 / 66.1 | local | 11.3 | Local coding in VRAM |
| `qwen4-35b-a3b` | xhigh | 24.0 | 21.7 | 16.1 | 18.9 / 79.6 | local | 49.2 | Local when VRAM is short |
| `claude-haiku-5-5` | medium | 22.1 | 15.2 | 16.1 | 31.7 / 59.6 | 0.46 | 5.3 | Triage |
| `gpt-6-luna` | medium | 16.3 | 2.5 | 12.8 | — | 0.05 | 3.3 | Triage |

**Across models:**

- Medium to high effort on a frontier model usually beats `max`: the last step costs $1.24 to $7.35 per AA point.
- Tests passed do not mean mergeable PRs. Kimi K3.1 Pro has a 43.7 pp gap between TB and FC, and Ling 3.3 Flash 37.2 pp.
- Advertised windows do not predict long-context synthesis (MLCR 58.9% on Opus 5.6 against 18.9% on SubQ's 4.19M window;
  MiMo-V2.6-Pro 12.8%).
- Cache-hit rate decides the bill on cache-heavy models: a poor host costs 1.6x to 3.4x more per task at the same list
  price.
- Some hosts pass tool-calling tests with 0% errors and still cut off or loop long reasoning. Host quality differs by
  model: in Vals' host index (`2026-11-10`) Fireworks beat the vendor on DeepSeek Flash and Kimi K3, and lost 41 pp on
  MiniMax-M3 coding.

## Models

### `gpt-6.3-astra` · GPT-6.3 Astra

- **Specs:** 1.05M context (922K in), 128K out. Text, image, audio, video (`video_read`), PDF. Effort `low`–`max`,
  `persistent` beta; no `none`, no Ultrafast. $8 / $40 / $0.40.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| persistent | 60.8 | — | — | — / 33.7 | 30.53 | 33.5 |
| max | 61.5 | 66.2 | 48.4 | 65.4 / 36.0 | 8.71 | 18.5 |
| xhigh | 58.9 | 66.7 | 44.6 | — / 41.8 | 3.38 | 8.8 |
| high | 57.6 | 64.1 | 45.0 | 62.8 / 47.0 | 2.39 | 5.6 |
| medium | 53.7 | 60.6 | 44.8 | 60.4 / 50.0 | 1.20 | 3.3 |
| low | 38.6 | 48.5 | 23.3 | — | 0.41 | 1.4 |

- **Speed:** 47–51 tok/s; first answer token 14.7 s at `high`, 176 s at `max`. Concise: 62M output tokens for the AA
  suite.
- **Fit:** frontier planning, hard debugging and cross-family review at `high`/`xhigh`; the fastest decision turnaround.
- **Traps:** it guesses more as effort rises (non-hallucination 50.0 at `medium` to 33.7 at `persistent`), so ground
  citations and reviews in files and tools. `low` drops 15.1 AA and 21.5 pp FC. `persistent` costs 3.5x `max` for 0.7 AA
  less. `xhigh` to `max` costs $2.11 per AA point.
- **Elsewhere:** Vals #1 (71.74%, $19.70); tbench.ai 68.18% in Codex ($1.7k) against 71.72% in Mini-SWE-agent; MLCR
  41.1%; VIALS 70.1%; Arena WebDev 1,938 at `max` *(secondary)*.
- **Data:** every OpenRouter ZDR endpoint carries `safety_retention: true`.

### `gpt-6.2-sol` · GPT-6.2 Sol

- **Specs:** 1.05M context (922K in), 128K out. Text, image. Effort `low`–`max`; rejects `none`. $2 / $10 / $0.10.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 53.8 | 60.1 | 44.4 | 61.6 / 44.6 | 1.14 | 11.5 |
| xhigh | 51.8 | 55.1 | 42.8 | — | 0.73 | 7.0 |
| high | 51.1 | 58.1 | 40.2 | 61.4 / 40.0 | 0.65 | 5.9 |
| medium | 47.9 | 53.5 | 41.4 | 59.2 / 38.9 | 0.47 | 4.3 |
| low | 35.9 | 37.9 | 31.4 | — | 0.22 | 2.1 |

- **Speed:** 66 tok/s; first answer token 2.9 s at `medium`, 92.9 s at `max`. Concise: 57M output tokens for the AA
  suite.
- **Fit:** everyday scoped builds, investigation and research at `medium`/`high`; the cheapest high-scoring coding
  model.
- **Traps:** `medium` edges `high` on FC (41.4 against 40.2).
- **Elsewhere:** tbench.ai 61.52% in Codex ($349).
- **Data:** OpenRouter ZDR only through OpenAI and Azure, all with `safety_retention: true`; Vertex and Bedrock are
  non-ZDR.

### `gpt-6.1-terra` · GPT-6.1 Terra

- **Specs:** 1.05M context (922K in), 128K out. Text, image. Effort `none`, `low`–`max` (default `medium`); tools need
  the Responses API. $1 / $5 / $0.05.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 47.1 | 56.6 | 42.1 | 47.6 / 65.5 | 1.08 | 17.0 |
| xhigh | 41.1 | 46.5 | 36.9 | — | 0.46 | 8.0 |
| high | 37.9 | 42.9 | 37.5 | 47.3 / 63.0 | 0.31 | 5.5 |
| medium | 33.7 | 31.8 | 34.5 | — | 0.20 | 3.6 |
| low | 25.0 | 15.2 | 24.5 | — | 0.08 | 1.6 |
| none | — | — | — | 40.7 / 22.9 | — | — |

- **Fit:** visual and UI drafting at `low`–`high`.
- **Traps:** without reasoning, non-hallucination falls from 65.5 to 22.9. `max` costs 2.3x `gpt-6.2-sol` `medium` and
  takes 4.0x as long.

### `gpt-6-luna` · GPT-6 Luna

- **Specs:** 1.05M context (922K in), 128K out. Text, image. Effort `none`, `low`–`max` (default `medium`); Chat tools
  need `none`. $0.10 / $0.50 / $0.01.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 24.4 | 12.6 | 25.2 | 39.6 / 20.7 | 0.27 | 10.9 |
| xhigh | 20.6 | 8.1 | 18.4 | — | 0.16 | 6.6 |
| high | 18.8 | 5.1 | 18.6 | — | 0.11 | 5.4 |
| medium | 16.3 | 2.5 | 12.8 | — | 0.05 | 3.3 |
| low | 8.9 | 0.0 | 2.2 | 36.1 / 15.2 | 0.005 | 0.5 |

- **Fit:** triage at `low`/`medium` only.
- **Traps:** `high`–`max` cost 1.4x–3.5x `gpt-6.1-terra` `low` for 0.6 to 6.3 AA less.
- **Data:** non-ZDR on OpenCode Go (30 days or more).

### `claude-opus-5-6` · Claude Opus 5.6

- **Specs:** 1M context, 128K out. Text, image, PDF. Effort `low`–`max`; the API and Claude Code default to `medium`,
  Orca reports `high`, so pass it. Adaptive thinking always on. Strict tools up to 256. $4 / $20 / $0.20; fast mode $8 /
  $40, up to 2.5x speed, on Google Cloud only *(secondary)*.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 65.2 | 73.7 | 50.9 | 76.2 / 69.0 | 11.54 | 26.5 |
| xhigh | 62.1 | 68.7 | 53.2 | — | 3.48 | 9.3 |
| high | 61.2 | 67.7 | 53.2 | 74.9 / 65.3 | 2.20 | 6.1 |
| medium | 58.9 | 66.2 | 52.9 | 74.2 / 64.8 | 1.62 | 4.7 |
| low | 58.7 | 64.6 | 54.3 | — | 1.44 | 4.4 |

- **Speed:** 122–125 tok/s; first answer token 14.4 s at `high`, 146 s at `max`. Uses 35–45% fewer output tokens than
  Opus 5.5 at `medium`–`xhigh`.
- **Fit:** the strong default at `medium`/`high` for ordinary engineering and source-code review, also frontier
  planning. The curve is flat: `low` beats Opus 5.5 `max` at about 12% of its cost, `high` matches Astra `max` at 25%,
  and `medium` ($1.62) beats Sonnet 5.6 `high` ($1.42) on every AA metric.
- **Traps:** avoid blind `max`: 5.2x the cost of `high`, 26.5 minutes, more timeouts, and lower FC (50.9 against a 54.3
  peak at `low`) and Vals scores. `xhigh` to `max` costs $2.54 per AA point. It trails Opus 5.5 and Sonnet 5.5 on
  Briefcase (1757 against 1787 and 1804) and the retired GDPval v2.1 (1769 against 1866 and 1838).
- **Safeguard fallbacks:** `cyber` to Opus 4.8, `bio` to Opus 5, `frontier_llm` (pretraining research, nonstandard ML
  kernels; training-time reductions also limit knowledge) and `cryptanalysis` (with adjacent theoretical math) to Opus
  5.5. For recurring `cyber` or `bio` use `gpt-6.3-astra`; for the other two, Opus 5.5 or Sonnet 5.6.
- **Elsewhere:** Vals #3 at `high` (70.03%, $10.98), 68.66% at `max` ($27.30). Its Vals RSI #1 (43.4%) imputes Opus 5.5
  for two refused AI-R&D tasks (18.5% if scored zero); on Vals TB it fell back on 26 of 198 runs, 3 of 3 LLM-training
  runs were blocked, and it loses 7.6 points if those fail. tbench.ai 70.30% in Claude Code ($3.7k). AutomationBench
  91.8% and ATLAS-Finance 30.7% (both lead); MLCR 58.9% at `max`; VIALS 67.8%; leaked-answer cheating 3.3% (17.3% on
  Opus 5.5). Arena at `high` *(secondary)*: WebDev 1,853, Agent Task Outcome 1,454.
- **Data:** a Covered Model: 30-day API retention unless a Legacy ZDR exemption or the EFS ZDR beta applies (else `400`
  on the API, `403` on Google-managed Vertex). No OpenRouter ZDR. For strict ZDR use Opus 5.5 or Sonnet 5.6.

### `claude-fable-5-2` · Claude Fable 5.2

- **Specs:** 1M context, 128K out. Text, image, PDF. Effort `low`–`max` (default `high`); adaptive thinking always on.
  $8 / $40 / $0.20.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 61.9 | 62.1 | 48.8 | 79.1 / 40.7 | 32.67 | 51.6 |
| xhigh | 59.0 | 62.1 | 47.6 | — | 18.22 | 30.5 |
| high | 58.1 | 60.1 | 49.1 | 77.2 / 42.0 | 11.00 | 18.8 |
| medium | 53.6 | 55.6 | 41.3 | — | 4.57 | 8.7 |

- **Speed:** 108 tok/s; first answer token 23.5 s at `high`, 248 s at `max`. 273M output tokens for the AA suite at
  `max`.
- **Fit:** frontier planning and review at `high`.
- **Traps:** `max` costs 9.4x Opus 5.6 `xhigh` for 0.2 AA less, though it leads HLE-Diamond (80.2%) and Briefcase
  (1778). `high` edges `xhigh` and `max` on FC. `high` to `xhigh` costs $7.35 per AA point.
- **Elsewhere:** Vals #2 (70.35%); VIALS 69.2%. Azure Fast fails 7.5% of calls at $59.63 per task, against 0.0% on
  Anthropic Fast.
- **Data:** a Covered Model, with the same terms as Opus 5.6. No OpenRouter ZDR.

### `claude-sonnet-5-6` · Claude Sonnet 5.6

- **Specs:** 1M context, 128K out. Text, image, PDF. Effort `low`–`max` (default `medium`, so pass it); adaptive
  thinking always on. $2 / $10 / $0.10.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 59.3 | 62.6 | 48.9 | 71.6 / 65.4 | 7.96 | 21.9 |
| xhigh | 57.4 | 61.6 | 51.1 | — | 2.84 | 10.3 |
| high | 54.3 | 57.1 | 52.4 | 70.6 / 60.8 | 1.42 | 5.9 |
| medium | 49.1 | 52.0 | 48.2 | 69.7 / 57.3 | 0.74 | 3.4 |
| low | 45.9 | 46.0 | 44.6 | — | 0.56 | 2.6 |

- **Speed:** 160–170 tok/s; first answer token 17.1 s at `high`, 128 s at `max`.
- **Fit:** scoped builds, investigation and research at `medium`/`high`; ZDR API lanes on Bedrock or Vertex;
  LLM-pretraining work that Opus 5.6 blocks.
- **Traps:** on the API, `xhigh` costs 2.0x Opus 5.6 `low` for 1.3 AA less, and `max` 3.6x Opus 5.6 `high` for 1.9 AA
  less. FC peaks at `high` (52.4) and falls to 48.9 at `max`; Vals peaks at `high` too, with more timeouts at `max`.
  `xhigh` to `max` costs $2.68 per AA point.
- **Safeguard fallbacks:** `cyber` to Sonnet 5; `cryptanalysis` and `bio` to Sonnet 5.5; nonstandard ML kernels to
  Sonnet 5, with no pretraining classifier.
- **Elsewhere:** Vals #8 at `high` (68.28%, $6.10), 67.54% at `max`, fallbacks on 12 of 198 TB runs. tbench.ai 69.39% in
  Claude Code ($1.7k), 6.8 pp above Mini-SWE-agent and within 0.9 pp of Opus 5.6 at 45% of its cost. MLCR 47.8%; VIALS
  69.2%. Arena Agent at `max` *(secondary)*: Outcome 1,387, Index 1,341.
- **Data:** not a Covered Model: standard commercial ZDR, and 2 OpenRouter ZDR endpoints on Bedrock/Vertex.

### `claude-opus-5-5` · Claude Opus 5.5

- **Specs:** 1M context, 128K out. Text, image, PDF. Effort `low`–`max` (default `medium`); adaptive thinking always on.
  $4 / $20 / $0.20.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 55.1 | 59.1 | 46.9 | 65.5 / 49.7 | 12.22 | 27.9 |
| xhigh | 53.6 | 59.6 | 44.2 | — | 7.40 | 18.3 |
| high | 47.6 | 56.1 | 35.9 | 64.8 / 36.1 | 4.17 | 10.5 |
| medium | 44.7 | 53.0 | 33.1 | — | 2.91 | 7.8 |
| low | 31.8 | 31.3 | 15.8 | — | 1.16 | 3.5 |

- **Speed:** 114–120 tok/s.
- **Fit:** only where Opus 5.6 does not serve: strict-ZDR API use, `frontier_llm` and `cryptanalysis` fallbacks, and
  knowledge work like Briefcase (1787) or GDPval. Otherwise the 5.6 models beat it at every effort.
- **Data:** not a Covered Model: standard commercial ZDR, and 2 OpenRouter ZDR endpoints on Bedrock/Vertex.

### `claude-sonnet-5-5` · Claude Sonnet 5.5

- **Specs:** 1M context, 128K out. Text, image, PDF. Effort `low`–`max` (default `high`). $2 / $10 / $0.10. 154 tok/s at
  `max`.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 52.2 | 66.2 | 41.9 | 51.5 / 56.7 | 12.24 | 37.8 |
| xhigh | 46.4 | 56.6 | 35.6 | — | 4.94 | 17.6 |
| high | 37.7 | 43.9 | 25.5 | 50.3 / 36.4 | 1.98 | 8.6 |
| medium | 27.9 | 30.3 | 11.0 | — | 0.94 | 4.6 |

- **Fit:** at `xhigh`/`max` only, for the same exceptions as Opus 5.5 (Briefcase 1804). Otherwise the 5.6 models beat
  it.
- **Traps:** it collapses below `xhigh`. On Google Vertex a 95.3% cache-hit rate with 6.0x cache writes costs $17.66 per
  task, against $10.89 on Bedrock.

### `claude-haiku-5-5` · Claude Haiku 5.5

- **Specs:** 1M context, 128K out. Text, image, PDF. Effort `low`–`max` (default `medium`). $0.10 / $0.50 / $0.01 up to
  100K prompt tokens, 5x above.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 34.2 | 34.3 | 34.9 | 34.7 / 65.8 | 2.28 | 18.2 |
| xhigh | 31.2 | 28.8 | 29.9 | — | 1.33 | 11.3 |
| high | 26.3 | 22.7 | 23.2 | — | 0.84 | 8.0 |
| medium | 22.1 | 15.2 | 16.1 | 31.7 / 59.6 | 0.46 | 5.3 |
| low | 17.2 | — | — | — | 0.18 | 3.0 |

- **Speed:** 257 tok/s; first answer token 177 s at `max`. 304M output tokens for the AA suite at `max`.
- **Fit:** triage at `low`/`medium` only.
- **Traps:** `high`–`max` cost 1.5x–4.1x Sonnet 5.6 `low` for 11.8 to 19.7 AA less.
- **Data:** non-ZDR on OpenCode Go (30 days or more).

### `gemini-4-neon` · Gemini 4 Neon

- **Specs:** 1M shared context, 64K out sync (1M background). Text, image, audio, video, PDF/Office/ODF. Effort
  `low`–`xhigh` (default `high`; no `max`). $3 / $15 / $0.15.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| xhigh | 59.4 | 65.2 | 44.4 | 60.5 / 85.6 | 7.54 | 20.8 |
| high | 56.8 | 63.6 | 43.3 | 59.4 / 86.1 | 4.36 | 13.7 |
| medium | 50.5 | 55.1 | 36.9 | 57.9 / 83.8 | 2.18 | 7.7 |
| low | 38.8 | 32.8 | 26.9 | — | 1.02 | 3.5 |

- **Speed:** 125–127 tok/s; first answer token 27.6 s at `high`, 55.7 s at `xhigh`. 267M output tokens for the AA suite
  at `xhigh`.
- **Fit:** planning, hard debugging and review at `high`/`xhigh`; native audio, video and Office at a flat 1M, with
  about 86% non-hallucination.
- **Traps:** `high` to `xhigh` costs $1.24 per AA point.
- **Elsewhere:** Vals #4 (69.76%) and #1 on Finance (68.31%); tbench.ai 61.21% in agy; VIALS 71.1%, the best. API errors
  2.3%.
- **Data:** every OpenRouter ZDR endpoint carries `safety_retention: true`.

### `gemini-helium` · Gemini Helium

- **Specs:** 1M shared context (512K in agy), 64K out sync. Text, image, audio, video, PDF/Office/ODF. Effort
  `low`–`xhigh`, `minimal` on the API only (default `high`; OpenRouter `medium`). $1.50 / $7.50 / $0.075.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| xhigh | 55.3 | 62.1 | 40.2 | 55.9 / 81.9 | 3.80 | 12.1 |
| high | 50.1 | 58.6 | 37.1 | 53.8 / 84.2 | 2.25 | 7.4 |
| medium | 39.9 | 39.4 | 23.8 | — | 0.91 | 3.3 |
| low | 25.1 | 9.6 | 9.6 | — | 0.21 | 1.2 |
| minimal | 20.9 | 7.1 | 6.1 | 48.7 / 40.8 | 0.15 | 0.9 |

- **Speed:** 218–229 tok/s; first answer token 16.1 s at `high`, 28.1 s at `xhigh`. 310M output tokens for the AA suite
  at `xhigh`.
- **Fit:** research, media extraction and scoped builds at `high`; knowledge work at `xhigh` (Briefcase 1751 for $282
  against $2,029 on Opus 5.6 `max`). `high` trails Neon `medium` slightly on AA but beats it on TB and speed.
- **Traps:** keep `high` as the floor: `medium` loses 10.2 AA and 19.2 pp TB, and `minimal` drops non-hallucination from
  84.2 to 40.8. Keep it off open architecture, security-boundary planning and multi-wave orchestration.
- **Elsewhere:** Vals #12 (63.55%, $1.66, 9m10s); tbench.ai 60.61% in agy ($742); MLCR 35.6%. API errors 0.0%.
- **Data:** implicit caching only; no `eu`/DRZ on Vertex. Every OpenRouter ZDR endpoint carries `safety_retention:
  true`.

### `gemini-4-carbon` · Gemini 4 Carbon (`argon` and `gemini-4-argon` route here)

- **Specs:** 1M shared context, 64K out sync (1M background). Text, image, audio, video, PDF/Office/ODF. Effort `low`,
  `medium`, `high` (default `medium`). $4 / $20 / $0.20. 78 tok/s; first answer token 68.1 s at `high`.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| high | 55.3 | 66.7 | 40.6 | 58.3 / 88.6 | 8.75 | 28.6 |
| medium | 53.5 | 61.6 | 39.5 | 48.9 / 95.8 | 7.45 | 22.5 |
| low | 50.3 | 62.1 | 29.6 | — | 8.05 | 20.1 |

- **Fit:** `medium` for its 95.8% non-hallucination. Otherwise Neon and Helium do better at a half to a quarter of the
  cost.
- **Elsewhere:** tbench.ai 64.55% in agy; MLCR 19.4%. API errors 7.8% (`argon`: 7.4% on Vertex, 10.9% on AI Studio).
- **Data:** every OpenRouter ZDR endpoint carries `safety_retention: true`. `gemini-4-argon` on OpenCode Go is non-ZDR
  (55 days).

### `gemini-4-hydrogen` · Gemini 4 Hydrogen

- **Specs:** 1M shared context, 64K out sync (1M background). Text, image, audio, video, PDF/Office/ODF. Effort
  `low`–`xhigh` (default `high`; no `max`). $1.50 / $7.50 / $0.075; implicit caching only.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| xhigh | 50.9 | 56.1 | 39.0 | 50.5 / 91.5 | 3.74 | 14.1 |
| high | 47.3 | 56.1 | 36.3 | 48.2 / 91.3 | 2.19 | 8.5 |
| medium | 36.4 | 28.8 | 31.5 | — | 0.95 | 3.9 |
| low | 22.0 | 6.6 | 9.3 | — | 0.41 | 1.4 |

- **Fit:** none: Helium supersedes it.

### `gemini-3.8-flash` · Gemini 3.8 Flash

- **Specs:** 1M context, 64K out. Text, image, audio, video, PDF. Effort `low`, `medium`, `high` (default `medium`).
  $0.75 / $3.75 / $0.075, doubling on 2027-01-01 ($1.50 / $7.50; storage $0.50 to $1.00 per 1M per hour). `models.dev`
  already shows the new rates.
- **Scores:** no AA v5.1.1 composite. At `high`: TB 18.2, FC 18.7, Omni 50.5 / 44.9.

### `muse-ember-1.1` · Muse Ember 1.1

- **Specs:** 1M context (270K on OpenCode Go), 524K out. Text, image, audio, video, PDF; Go drops audio, Azure takes
  text and image only. Effort `minimal`–`max` (default `max`). $0.07 / $0.35 / $0.002.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 37.4 | 54.0 | 29.7 | 25.0 / 75.8 | 0.093 | 6.8 |
| xhigh | 35.7 | 45.5 | 27.0 | — | 0.080 | 5.9 |
| high | 33.8 | 41.9 | 25.9 | 24.7 / 78.3 | 0.066 | 5.0 |

- **Speed:** 281–292 tok/s; first answer token 13.8 s at `max`.
- **Fit:** bounded work and parallel sweeps at `max`, the lowest verified cost per task.
- **Traps:** `high` saves only $0.027 per task and loses 12.1 pp TB. Recall is weak (25.0% accuracy), so back it with
  runnable checks or a stronger verifier.
- **Elsewhere:** Vals #16 (61.72%, $0.14); tbench.ai 47.27% in Muse Code at `xhigh` ($34).
- **Data:** use Meta's own API: no training in Standard mode. Non-ZDR on OpenCode Go (30 days); every OpenRouter ZDR
  endpoint carries `safety_retention: true`.

### `muse-wonder-1.0` · Muse Wonder 1.0 (`Wonder Full` has no API ID)

- **Specs:** 1M context. Text, image, audio, video, PDF. Effort `minimal`–`max` (default `max`). $4 / $20 / $0.20. 172
  tok/s; first answer token 15.1 s at `max`.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| full | 46.5 | 55.6 | 37.8 | 41.0 / 82.4 | — | — |
| max | 40.3 | 53.5 | 27.9 | 38.0 / 79.1 | 8.32 | 11.3 |
| high | 36.7 | 39.4 | 26.6 | — | 5.64 | 8.0 |

- **Traps:** `high` costs 60x Ember 1.1 `max` for 0.6 AA less. It earns its price only for recall (38.2% against 25.0%)
  or on hosts that strip Ember's modalities.
- **Elsewhere:** Wonder Full scores 50.0% on GDP.pdf.

### `muse-spark-1.3` · Muse Spark 1.3

- **Specs:** 1M context. Text, image, audio, video, PDF. Effort `minimal`–`max` (default `high`). $1.25 / $4.25 / $0.15.
  No scores in this snapshot.

### `Muse-Glimmer-1.5-30B` · Muse Glimmer 1.5 (local)

- **Specs:** 30B dense, Apache 2.0, more than 1M context. Text, image, video. Effort `low`–`xhigh` (default `xhigh`).
  Self-hosted; $0.30 / $1.20 / $0.04 on OpenRouter ($2.77 per task).

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| xhigh | 31.0 | 34.8 | 26.2 | 20.9 / 66.1 | local | 11.3 |

- **Hardware:** 4-bit weights (15.7–16.4 GB) need at least 24 GB VRAM or 32 GB unified memory, and decoding collapses if
  they spill to RAM. On a 16 GB GPU, test 2- or 3-bit quants (12.4–14.1 GB) against `qwen4-35b-a3b`.
- **Fit:** local, private coding when it fits in VRAM. Beats `qwen4-35b-a3b` with 3.7x fewer output tokens (74.5K per
  task).
- **Traps:** 20.9% recall, so verify against tools and primary files. First answer token 89.8 s.

### `kimi-k3.1-pro` · Kimi K3.1 Pro (Moonshot; also `kimi-k3.1-pro-fast` on OpenCode Go)

- **Specs:** open weights (custom license), 2.8T/104B. 1M context and out (944K on OpenRouter). Text, image, video.
  Effort `low`, `high`, `max` (default `max`); OpenCode Go disables temperature and `top_p`. $2 / $10 / $0.20, High
  Speed 2x.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 43.2 | 69.2 | 25.5 | 48.9 / 62.7 | 4.55 | 40.7 |

- **Speed:** 32.7 tok/s and 163.8 s to the first answer token on Moonshot's API (first token 3.8 s). Modal and Systalyze
  are far faster.
- **Fit:** bounded third-family review and builds at `max`; the best TB below the frontier.
- **Traps:** passes tests but writes PRs that maintainers would reject (TB 69.2, FC 25.5). AA `high` is unverified.
  Input and cache are 69% of its cost. Keep it off open architecture, security-boundary planning and multi-wave
  orchestration.
- **Elsewhere:** GDP.pdf 50.6% (#1); Vals #18 (61.15%); tbench.ai 59.70% in Claude Code ($1.1k); MLCR 38.3%; VIALS
  44.5%.
- **Hosts:** Modal ($3.92 per task, 132 tok/s, ZDR) and Systalyze (380 tok/s, not on OpenRouter) had 0% errors. Verda's
  59.0% cache-hit rate raises a task to $13.43. SiliconFlow is below reference accuracy (97.1%).
- **Data:** `kimi-k3.1-pro`: 37 OpenRouter ZDR endpoints (`safety_retention: false`), 0-day retention on OpenCode Go, and
  ZDR on Moonshot's API by enterprise request. `kimi-k3.1-pro-fast` has no recorded retention on OpenCode Go.

### `kimi-k3.2-flash` · Kimi K3.2 Flash (Moonshot)

- **Specs:** closed at launch. 1M context and out (944K on OpenRouter). Text, image, video. Effort `low`, `high`, `max`
  (default `high`); OpenCode Go disables temperature and `top_p`. $0.30 / $1.20 / $0.006. Moonshot's own API is not GA
  ("contact sales").

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 43.7 | 58.6 | 30.3 | 35.8 / 69.2 | 1.64 | — |

- **Fit:** watch before making it a default: best AA below the frontier (43.65) with cheap cache reads, but speed and
  tbench.ai are pending.
- **Traps:** cache-write price is disputed: $0.60/M (2.0x) on AA, $0.30/M (1.0x) on OpenCode Go, none on OpenRouter.
  Check billing before long runs.
- **Elsewhere:** GDP.pdf 49.0%. Arena at `max` *(secondary)*: WebDev about 1,776–1,780 (#5), Coding 1,268.
- **Data:** no OpenRouter ZDR; 0-day retention on OpenCode Go.

### `MiniMax-M4` · MiniMax M4 (`minimax-m4` on OpenCode Go and OpenRouter)

- **Specs:** 1M context, 262K out (524K on OpenRouter). Text, image, video. Effort `low`–`max` (default `max`). $0.80 /
  $3.10 / $0.05, Highspeed 2x. Weights are not downloadable, although the vendor calls it open-weight.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 43.4 | 58.6 | 32.9 | 41.0 / 58.4 | 1.80 | 34.2 |
| low | 37.8 | 52.5 | 22.4 | — / 33.1 | 1.19 | 24.6 |

- **Speed:** 88.6 tok/s; first token 1.1 s but first answer token 119.0 s at `max`.
- **Fit:** bounded work at `max` only.
- **Traps:** below `max`, non-hallucination falls from 58.4 to 39.2–40.4 (`medium`–`xhigh`) and TB to 41.9–48.5. Keep it
  off open architecture, security-boundary planning and multi-wave orchestration.
- **Elsewhere:** Vals #15 (61.90%, $2.35); VIALS 47.9%.
- **Data:** keep private data off MiniMax's own API. In Nov 2026 it confirmed that security monitoring had logged and
  probed URLs from forwarded requests, ZDR ones included; it says this is now off for B2B traffic. Use the 2 OpenRouter
  ZDR hosts, Modal NVFP4 and Fireworks (`safety_retention: false`). OpenCode Go flags 0-day retention; weigh that
  against the incident.

### `deepseek-v4.1-flash` · DeepSeek V4.1 Flash 1214 (`deepseek-flash` on DeepSeek's own API)

- **Specs:** MIT, 552B/16B. 1M context, 384K out. Text, image. Effort `none`, `low`, `high` (default), `max`; `medium`
  and `xhigh` run as `high`, `minimal` as `low`. $0.30 / $1.20 / $0.006 at peak (Mon–Fri 01:00–04:00Z and 06:00–10:00Z,
  except Chinese public holidays), half off-peak ($0.15 / $0.60 / $0.003).

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 39.6 | 55.6 | 28.4 | 38.8 / 35.8 | 1.17 | 22.9 |
| high | 37.4 | 54.5 | 26.9 | 37.8 / 40.3 | 1.14 | 23.7 |

- **Speed:** 213 tok/s; first answer token 31.3 s at `max`. 205M output tokens for the AA suite.
- **Fit:** bounded work and parallel sweeps at `high`/`max` with runnable checks.
- **Traps:** non-hallucination is only 35.8–40.3. Vals Code Migration falls as effort rises (57.2% `low`, 54.4% `high`,
  53.9% `max`).
- **Elsewhere:** Vals #17 (61.46%); tbench.ai 56.97% in Claude Code ($69).
- **Hosts:** ZDR on CoreWeave, Parasail, Together, DigitalOcean, Modal and Fireworks (accuracy untested on 1214); Crusoe
  had 0.0% errors ($2.25 per task). Avoid Makora (10.2% errors), Databricks Fast (7.3%, $8.43), Novita (4.0%), LithosAI
  Ultra Chat (3.4%, $13.10), Verda ($5.08) and Modal Fast (below reference, BFCL 41.7%).
- **Data:** 60 OpenRouter ZDR endpoints. OpenCode Go has 0-day retention by a monthly ZDR term that renews 2026-12-31,
  and its docs require the `Global` region.

### `glm-5.4` · GLM-5.4 (Z.ai; `z-ai/glm-5.4` on OpenRouter)

- **Specs:** open weights (custom license), 754B/40B. 1M context, 128K out. Text, image, video, PDF (no video on
  OpenCode Go). Effort `low`, `high`, `max` (default `max`), reasoning always on; the Coding Plan runs `medium` as
  `high`, `xhigh` as `max` and disabled as `low`. $1.40 / $4.40 / $0.26.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 37.2 | 46.5 | 28.2 | 26.0 / 88.1 | 6.57 | 15.8 |
| high | — | 37.4 | 24.3 | 35.1 / 48.0 | — | — |
| low | 26.6 | 33.8 | 16.2 | 31.8 / 46.1 | 3.43 | 10.4 |

- **Speed:** 91.5 tok/s; first answer token 35.4 s at `max`.
- **Fit:** opt-in specialist at `max` only, for small PDF jobs or where 88.1% non-hallucination matters.
- **Traps:** below `max`, non-hallucination collapses (48.0 at `high`, 46.1 at `low`) and TB loses 9.1 and 12.7 pp.
  Input and cache are 89% of its cost. Keep it off open architecture, security-boundary planning and multi-wave
  orchestration.
- **Elsewhere:** Vals #28 (56.09%, $6.39); tbench.ai 44.24%; MLCR 20.6%; VIALS 35.5%.
- **Hosts:** Systalyze (392 tok/s), Modal (326 tok/s, ZDR, $6.45 per task) and Mistral ($4.68, ZDR) had 0% errors; Z.ai
  5.8%, Crusoe and Baseten 3.0%, Multiverse 1.9% (accuracy untested). FriendliAI matches reference accuracy (101.2%).
  Verda's 61.5% cache-hit rate raises a task to $16.21.
- **Data:** Z.ai's own API and Coding Plan: see its provider bullet. 21 OpenRouter ZDR endpoints (`safety_retention:
  false`; Mistral, Baseten and Morph read cache at $0.18/M), but Z.AI and Alibaba there are non-ZDR. 0-day retention on
  OpenCode Go.

### `glm-5.3` · GLM-5.3 (Z.ai; `z-ai/glm-5.3` on OpenRouter; also `glm-5.3-fast` and `glm-5.3-flash`)

- **Specs:** open weights (custom license), 753B/40B. 1M context, 128K out. Text only. Effort as GLM-5.4. $1.40 / $4.40
  / $0.26. 93.5 tok/s.
- **Scores:** no AA v5.1.1 composite. TB 40.9 `max`, 34.8 `low`; FC 21.6 and 12.7; Omni 32.3 / 61.1 and 31.9 / 36.8.
  tbench.ai 41.21%.
- **Fit:** none: `kimi-k3.1-pro`, `deepseek-v4.1-flash` and `muse-ember-1.1` supersede it.
- **Hosts:** several break it behind 0% errors and normal BFCL scores (52–57%, `glm-5.3-flash` included): Scaleway 67.2%
  of reference (7.6% on HLE), LithosAI Ultra Chat 73.3% with 2.38x reasoning tokens, FriendliAI 76.6% (78.6% on HLE),
  Wafer 83.2%.
- **Data:** `glm-5.3`: 42 OpenRouter ZDR endpoints (avoid unverified FP4), 0-day retention on OpenCode Go; for Z.ai's own
  API and Coding Plan see its provider bullet. `glm-5.3-fast` has no recorded retention on OpenCode Go.
- **Variants:** specs, scores and data terms here are for `glm-5.3` only. None are recorded for `glm-5.3-fast` or
  `glm-5.3-flash`, apart from the host defects above.

### `qwen4-max` · Qwen4 Max (Alibaba)

- **Specs:** closed. 1M context, 262K out (131K on OpenRouter). Text, image, video, PDF (no PDF on OpenCode Go or
  OpenRouter). Effort `low`, `high`, `xhigh`. $1.50 / $4.50 / $0.075 Intl ($1.425 / $4.275 on OpenRouter, explicit cache
  write 1.25x). 81.2 tok/s; first answer token 68.0 s.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| xhigh | 39.4 | 49.5 | 26.5 | 43.7 / 71.6 | 3.65 | 24.5 |

- **Fit:** enterprise operations only (EnterpriseOps-Gym #1, 48.5%). Otherwise skip.
- **Elsewhere:** tbench.ai 45.15%; MLCR 19.4%; VIALS 31.8%. Input and cache are 80% of its cost.
- **Data:** DashScope Intl does not train and keeps data up to 30 days by default, with enterprise ZDR. No OpenRouter
  ZDR; 0-day retention on OpenCode Go.

### `qwen4-35b-a3b` · Qwen4-35B-A3B (Alibaba, local)

- **Specs:** Apache 2.0, 35B/3B MoE. 1M context, 262K out. Text, image, video. Effort `low`–`xhigh` (default `xhigh`).
  Self-hosted; $0.06 / $0.36 / $0.003 on DashScope ($0.69 per task).

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| xhigh | 24.0 | 21.7 | 16.1 | 18.9 / 79.6 | local | 49.2 |

- **Fit:** local work where `Muse-Glimmer-1.5-30B` does not fit in VRAM: a MoE tolerates RAM spill.
- **Traps:** TB halves below `xhigh` (11.1 at `high`); non-hallucination is 49.4 without reasoning. Wordy: 278K output
  tokens per task.

### `mistral-5-flash` · Mistral 5 Flash (and Mistral 5 Nano)

- **Specs:** Public Preview, open weights (license has a >$1B revenue clause), 422B/24B; Nano 95B/7B at half price. 1M
  context, 256K out. Text, image. Effort `low`, `high` (default), `max`; reasoning always on. $0.21 / $0.60 / $0.025.
  Multi-turn reasoning must replay `ThinkChunk`.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 36.7 | 44.4 | 24.9 | 36.7 / 54.9 | 0.97 | 14.6 |
| Nano max | 33.5 | 33.8 | 28.2 | 19.7 / 82.4 | 0.57 | 7.8 |

- **Speed:** Flash 154 tok/s, Nano 291; first answer token 48.2 s and 26.7 s.
- **Elsewhere:** Vals #19 (60.25%); GDP.pdf 47.8%. Input and cache are 86% of its cost.
- **Data:** Mistral's ZDR excludes Labs and Public Preview models. OpenRouter lists one ZDR endpoint (`mistral/zdr`,
  `safety_retention: false`, $0.105 / $0.30 / $0.0125 on promotion) beside the non-ZDR `mistral/contributor`. Confirm
  the Preview terms before sending private repositories.

### `ling-3-3-flash` · Ling 3.3 Flash (InclusionAI; AA's name, no API ID yet)

- **Specs:** MIT, 560B/25B, released 2026-12-25. 1M context. Text, image, video. One default effort on AA. Price and
  speed pending.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| default | 41.1 | 61.1 | 23.9 | 34.0 / 79.2 | — | — |

- **Fit:** watch: the best MIT-licensed AA score, once hosted price, speed and ZDR settle.
- **Traps:** passes tests but writes weaker PRs (TB 61.1, FC 23.9).

### `subq-savant-1.5` · SubQ Savant 1.5 (Subquadratic)

- **Specs:** closed beta. 4.19M context and out (32K out on OpenRouter, 128K in IDEs). Text, image, PDF. Effort `low`,
  `high`, `max` (default `high`); temperature disabled. $0.10 / $0.50 / $0.01 ($0.05 / $0.25 on OpenRouter). 147 tok/s;
  first answer token 69.4 s.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| max | 37.5 | 47.0 | 31.9 | 39.8 / 36.2 | 0.92 | 31.3 |

- **Traps:** the window does not bring long-context synthesis (MLCR 18.9%). Uses 71.2M input tokens per task.
- **Data:** its own API keeps data up to 60 days, with enterprise ZDR on request. Non-ZDR on OpenRouter and OpenCode Go
  (30 days, limited regions).

### `step-5` · Step 5 (StepFun)

- **Specs:** hosted API, 600B/27B. 1M context, 64K out. Text, image, video. Effort `low`–`max`. $1 / $2.70 / $0.10. 164
  tok/s; first answer token 24.6 s.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| default | 36.6 | 45.5 | 25.1 | 50.1 / 63.9 | 1.90 | 6.4 |

- **Traps:** strong recall, but 8.5% on visual evidence (VIALS).
- **Data:** one OpenRouter ZDR endpoint, Together (see the OpenRouter notice below); 0-day retention on OpenCode Go.

### `amazon-ergo-1.0` · Amazon Ergo (`amazon/ergo-1.0` on OpenRouter)

- **Specs:** open weights (custom license), 1.1T/55B. 1M context. Text only. One default effort on AA. $1 / $3 / $0.03.
  330 tok/s; first answer token 16.7 s.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| default | 35.1 | 50.0 | 28.8 | 34.0 / 77.4 | 2.15 | 9.9 |


### `grok-4.7` · Grok 4.7 (xAI)

- **Specs:** closed. 500K context and out (450K on OpenRouter). Text, image, PDF (no PDF on OpenCode Go). Effort
  `low`–`xhigh` (default `high`). $2 / $6 / $0.50, doubling above 200K ($4 / $12 / $1); Priority 2x. 64.5 tok/s; first
  answer token 71.6 s.

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| xhigh | 34.4 | 25.3 | 28.9 | 42.7 / 80.0 | 16.07 | 32.6 |
| high | 33.7 | 25.8 | 27.5 | — | 13.13 | 25.2 |
| low | 27.9 | 16.2 | 21.8 | 45.7 / 66.2 | 4.38 | 13.2 |

- **Fit:** skip on the API: high cost for its scores. `high` to `xhigh` costs $4.21 per AA point, and input and cache
  are 90% of its cost.
- **Data:** self-serve ZDR through `x-zero-data-retention: true`, which turns off stateful Responses, Files and Batch. 4
  OpenRouter ZDR endpoints; non-ZDR on OpenCode Go (30 days).

### Tencent Hy4 (no API ID recorded)

| Effort | AA | TB | FC | Omni | $/task | Min |
|-|-|-|-|-|-|-|
| high | 32.2 | 37.9 | 31.2 | 50.0 / 10.9 | 1.19 | 15.1 |

- **Speed:** 94.5 tok/s; first answer token 62.4 s.
- **Traps:** only 10.9 non-hallucination.

### DeepSeek V4 Pro (no API ID recorded)

- **Fit:** skip. No AA v5.1.1 composite; at `max`: TB 14.1, FC 17.1, Omni 45.2 / 5.9.

## Provider and router terms

- **OpenAI:** above 272K input, the whole request costs 2x for input and cache and 1.5x for output. Cache writes cost
  1.25x (30 minutes) or 2.5x (12 hours, Responses API). Fast is 2x. Ultrafast is 3x on eligible models until 2027-02-28
  PT, then 6x *(secondary)*. Regional residency adds 10%.
- **Anthropic:** cache writes cost 1.25x (5 minutes) or 2x (1 hour). US-only inference adds 1.1x. The tokenizer since
  Claude 4.7 is about 30% denser. Claude 5.6 knows up to Oct 2026, drops the 300K-output beta, and returns `400` if
  earlier turns with thinking blocks are edited. Safeguard fallbacks are automatic in Anthropic's own products and
  opt-in on the API; ordinary secure coding and finding vulnerabilities in source code are allowed, while
  compiled-binary, exploit or defensive work outside the Cyber Verification Program counts as `cyber`. Eligible plans
  count usage at half from 2026-12-21 to 2027-01-03 *(secondary)*.
- **Google:** Carbon, Neon, Hydrogen and Helium have flat pricing to 1M. From 2027-01-12 Gemini 4 cache writes cost
  1.25x, with a 5-minute minimum for 0.05x reads and an opt-out. The free API tier trains on data, the paid tier does
  not. Individual Antigravity plans train unless **Telemetry** is off, and are not ZDR even then; Team and Workspace
  disable training by default. Helium shares Neon's quota in Antigravity. AI Studio has 0.5x flex and 1.8x priority
  tiers.
- **Meta:** the pay-as-you-go API runs in Standard mode (flat 1M, no training) and dropped its Contributor endpoints
  *(secondary)*. Muse Code subscriptions default to Contributor mode, which allows training, until it is turned off.
- **Z.ai:** the direct API has a Singapore DPA, no training on Business API data except for abuse and feedback, and ZDR
  by agreement. The GLM Coding Plan (from $18 a month) has no confirmed retention terms for individual plans, for either
  GLM. On it GLM-5.4 gets 1.5x the quota of GLM-5.3, and usage counts half outside Mon–Fri 14:00–18:00 UTC+8.
- **OpenCode Go:** retention is per model and stands in each block; none is recorded for `glm-5.3-fast`,
  `kimi-k3.1-pro-fast` and `minimax-m3.1-flash`. `beam-contributor` and `iceman-contributor-free` allow training.
- **OpenRouter:** its ZDR list mixes strict endpoints with `safety_retention: true` ones, which may keep prompts for
  abuse checks, sometimes without a flag (Vertex keeps only flagged prompts). Accounts below Enterprise allow these
  unless `ZDR only` is set. Sticky routing hashes the first system and user message for 60 minutes; pass `session_id` or
  `prompt_cache_key` to pin the first turn, and note that `provider.order` turns it off. A notice of `2026-11-22`
  disclosed past prompt leaks or security incidents at Together (June–July 2026), Prime Intellect, Novita, Phala, GMI,
  Atlas Cloud and StreamLake, so check current notices even for a listed ZDR host. US endpoints add 10% on Bedrock and
  Mistral, 25% on Fireworks and Together.

Before a launch, check the account's own eligibility, its ZDR and telemetry settings, and the harness's model list.
