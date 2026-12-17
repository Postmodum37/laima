# Model tiers and effort per role

Historical, 2026-12-15. Research into which model strength and reasoning effort suit each kind of session. Model
names, prices and defaults are as reported that day and will drift; current routing is chosen per user in
`local/Laima/setup.md`, with guidance in [the model routing reference](../../model-routing.md). Most numbers come from
vendor docs or vendor-run benchmarks and are directional.

## Findings

Five refinements to an initial guess, which the research otherwise confirmed:
- Default to the strong tier, not the frontier tier.
- Effort is the first knob, model tier the second.
- Read-only helpers get medium effort, not low.
- A fresh session is what makes a checker independent; a different model family is an optional extra.
- Escalate by failure type.

Tiers: T0 frontier, T1 strong, T2 efficient, T3 small.

| Role | Tier | Effort | Escalation | Why |
|-|-|-|-|-|
| Coordinator | T1 | medium; high per turn for kickoff briefs and final review | T0 only if T1 at high is shown insufficient | Vendors start agent workloads on the strong tier at medium (https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence, https://developers.openai.com/api/docs/guides/reasoning). Cognition's main agent keeps plan, ambiguity and final review and delegates the rest (https://cognition.com/blog/devin-fusion). Raising effort for briefs and final review was the research's own heuristic, untested |
| Lead (hard tasks only) | T1 | high | T0 at high when T1 at high or xhigh is stuck; xhigh or max only with a measured gain | Escalate tier only when high effort is stuck (https://aistudio.google.com/docs/choosing-a-model). A planner produced a small share of tokens but about two-thirds of the cost (https://cursor.com/blog/agent-swarm-model-economics). Frontier at high cost about twice strong at xhigh per solved task for the same score on a vendor benchmark subset |
| Worker | T2 (T1 at low or medium also valid) | medium | Ladder below | Medium for well-specified agentic coding, high for harder work (https://platform.claude.com/docs/en/build-with-claude/effort). Cheap models take 2–3× the turns on multi-step work unless the plan contains complete code (https://github.com/obra/superpowers/blob/main/skills/subagent-driven-development/SKILL.md) |
| Read-only helper | T3 | medium (high on some small models) | T2 if the report misses files | Small models at low effort are more likely to skip a search or check in long agent prompts |
| Checker (always a fresh session) | T1 | high | T0 or xhigh for whole-feature review and high-risk plan checks; a different family as an optional second look | Evidence below |
| Reconcile | none (a script) | n/a | T3 at medium if a model is needed | Practitioner reports only (https://github.com/gastownhall/gastown/discussions/1642) |

### Worker escalation
- An infrastructure crash is not a quality failure: rerun at the same tier and effort.
- Failure type picks the knob: skipped files, tests or verification → raise effort; full context, tried, and
  confidently wrong → raise the model
  (https://claude.com/resources/articles/claude-model-and-effort-level-in-claude-code).
- Ladder: first failed check reruns at high effort on the same tier; second moves to T1 at high; third goes to the
  Lead or the user. Superpowers uses a similar rule, moving fix rounds four and five one tier above the stuck worker.

### Why the defaults moved
1. **Strong, not frontier, by default.** The strong tier at default effort matched the previous frontier model on a
   vendor benchmark within noise at about a fifth of the cost per solved task. Mixed setups in one public build gave
   similar quality at costs differing up to eightfold.
2. **Effort first.** A multi-model setup must beat the single model's whole effort curve. Adding small-model subagents
   to a strong model at medium cut cost 32% and pass rate about 4 points, no better than lowering effort. Delegation
   won only for work with a long cost tail or larger than one context, so quick and medium tasks should not spawn
   helpers or Leads.
3. **Helpers at medium**, per the small-model guidance above.
4. **Checkers: fresh session over family**; evidence below.
5. **Rerun failures at higher effort.** About 40% cheaper than running everything at high for the same pass rate on
   one vendor's numbers. It needs a reliable failure signal (a weak checker defeats it) and costs wall-clock time; use
   it for the saving, not a lift.
6. **Avoid max.** One study found high to max added 58% more reasoning tokens with no measurable gain
   (https://agenteconomics.org/posts/reasoning-effort-returns); another reported a gain under two points for over 70%
   more cost per task (https://vulcanbench.com/models/gpt-6-astra.html). A third claim of a large gap could not be
   loaded and was discounted.

### Effort curve (one vendor, one benchmark subset)

| Effort | Solved | Cost per solved task |
|-|-|-|
| low | 87.4% | $0.12 |
| medium | 92.8% | $0.22 |
| high | 95.5% | $0.30 |
| xhigh | 96.5% | $0.75 |

Harm from high effort on simple tasks was mostly latency and cost rather than accuracy; over-thinking evidence was
mixed and partly secondary.

### Cross-family and fresh review
- A preregistered replay of 183 reviews found cross-family reviewers failed 3 of 4 checkpoints; a second look after a
  whole feature found missed bugs in more than half of 30 features from either family, with largely disjoint finds
  (https://stephens.page/blog/fresh-eyes-beat-a-second-family/paper/fresh-eyes-beat-a-second-family.pdf).
- A 900-session study found a top-tier cross-model reviewer no better than a fresh same-model one, but one cross-model
  plus one fresh review matched more planted errors than two fresh reviews, 56.7% against 42.7%; a lightweight
  cross-model reviewer did no better (https://arxiv.org/html/2610.01471v1).
- So checkers should not be on the small tier, and a cross-family second look is worth buying for high-risk work.
- Fresh context is the independence mechanism (https://factory.com/news/missions-architecture,
  https://cognition.com/blog/multi-agents-working).
- Acting on findings matters: in one pipeline the author declined two of six escaped bugs its own review had raised,
  which argues for fix-or-justify on every checker finding.

### Escalation and routing data
- A test-gated timeout cascade cut GPU-hours 16.4% overall at equal accuracy on open-weight models
  (https://arxiv.org/html/2611.24324).
- A vendor-run router solved 96–100% of 176 single-file tasks for 56–70% less than the strongest model alone; the page
  says it is not independent and does not carry over to agent sessions (https://www.coderouter.io/benchmark).
- Retrying cheap and escalating succeed on different cases, so one cheap retry before escalating can pay; one
  calibrated point beat always-escalate at 35% of its recovery cost (https://arxiv.org/html/2607.19338v1).
- An advisor pattern gained 1.7 points, at the edge of noise, for about 2.1× the cost, and only when the executor
  actually consulted the advisor; not a basis for the design.

## Config shape proposed

Configuration names tiers and effort, not models, so it stays adapter-neutral; each adapter pins model IDs and clamps
an unsupported effort down to the nearest supported level.

```yaml
effort_scale: [low, medium, high, xhigh, max]   # adapter clamps down to nearest supported
roles:
  orchestrator: {tier: strong, effort: medium, bump: {kickoff_brief: high, final_review: high}}
  lead:         {tier: strong, effort: high, escalate_on: {stuck_after: 2, to: {tier: frontier}}}
  worker:       {tier: efficient, effort: medium,
                 escalate_on: [{failure: skipped_verification, to: {effort: high}},
                               {failure: wrong_with_context,   to: {tier: strong, effort: high}},
                               {failure: infra_crash,          to: same}],
                 max_rounds: 3, then: lead_or_user}
  helper:       {tier: small, effort: medium, escalate_on: [{missed_files: {tier: efficient}}]}
  checker:      {tier: strong, effort: high, session: fresh,
                 final_review: {tier: frontier_or_xhigh}, second_look: {family: different, when: high_risk}}
  reconcile:    {kind: script}
adapter:
  tiers: {frontier: <model>, strong: <model>, efficient: <model|null>, small: <model>}
  capabilities: {midsession_effort_change: bool, family: <string>}
```

Adapter pitfalls noted: short model aliases can resolve to older models on some providers, so pin IDs; a harness's
built-in explore subagent may follow the parent's model rather than a small one; a mid-session effort change keeps the
prompt cache on some providers and needs a fresh session on others.

### Provider mapping on 2026-12-15

| Tier | Anthropic | OpenAI | Google |
|-|-|-|-|
| T0 frontier | Fable 5.2 | GPT-6.3 Astra | Gemini 4 Carbon |
| T1 strong | Opus 5.5 | GPT-6.2 Sol | Gemini 4 Neon |
| T2 efficient | Sonnet 5.5 | none clear (Sol at low or medium) | Gemini 4 Hydrogen |
| T3 small | Haiku 5.5 | GPT-6 Luna | Gemini 3.5 Flash-Lite |

Effort controls differed by provider (low to max on Anthropic and OpenAI, `thinking_level` on Google with per-model
ranges and defaults); one vendor's docs disagreed with each other on a model's default.

## Tuning experiment proposed (not run)
Same fixture as the orchestration deciding test. Arms: single-model baselines at low, medium and high; the recommended
config; workers on T3; workers on T1 at low; checker as fresh same-family, then cross-family, then T3. A multi-model arm
must beat the baselines' cost-versus-correctness curve; plant known defects to measure checker catch rate. Metrics:
cost per completed task, correctness, turns per unit, escalation count and type, time from `needs_user` to the user
being told, missed handoffs, post-compaction score, stray-message cost. A crash should trigger a same-tier rerun, not
escalation. Three to five runs per arm: four reruns at identical settings varied by up to six solved instances.

## Compared with the step notes' effort guidance
The [step notes](step-notes.md) defaulted most steps to mid-tier at medium, Plan to high effort, and Explore and
Research workers to low tier at low effort. Points of difference: the research put helpers at medium, not low; the
notes said "mid-tier" and "high-tier" where the research used T0 to T3, so one vocabulary needs mapping in the
adapter; Plan's high effort at mid tier already matched "effort first, tier second".

## Gaps the research named
Almost all cost and quality numbers were vendor-reported. Not verified: several secondary figures and an over-thinking
paper. Snippet only: some tools' model pairings, OpenHands, per-subagent guidance in one framework, and anecdotes seen
through a mirror. Stale: some architect/editor results from 2024. Not mapped: several other model families.
