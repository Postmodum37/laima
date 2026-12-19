# Choosing a model and effort

Use this guide when several eligible routes remain for a launch, a Lead's child or a helper
(§ Choosing among eligible routes), when proposing or changing `local/Laima/setup.md` § Roles, comparing providers or
modalities, translating effort levels across harnesses, or checking whether a better-value route or fallback fits a
role. For any launch,
[Which harness, model and effort](../.agents/skills/launch/SKILL.md#which-harness-model-and-effort) applies the user's
choice, project constraints, budget and consent under [Authority](../AGENTS.md#authority) first.
`local/Laima/setup.md` says which routes are eligible and wins wherever it fixes a choice; among the routes it leaves
open, this guide and the dated comparison inform the choice. Nothing here grants access, spend or consent or
prescribes a global default.

Volatile model specs, prices and benchmark checks live separately in the
[December 2026 report](model-routing-2026-12.md): jump directly to the
[model catalog](model-routing-2026-12.md#model-catalog) (API IDs, context, modalities, effort sets and defaults),
[strengths, limitations and use cases](model-routing-2026-12.md#strengths-limitations-and-use-cases),
[comparison and effort options](model-routing-2026-12.md#comparison),
[billing and data terms](model-routing-2026-12.md#billing) or
[corrections](model-routing-2026-12.md#corrections).

## Choosing among eligible routes

Read this before choosing whenever several eligible routes remain and no user pick, `Today's rule` or project pin
decides ([launch item 3](../.agents/skills/launch/SKILL.md#which-harness-model-and-effort)). Eligibility is settled
first and is not traded for a score: authority, privacy, project pins, required tools, review independence and budget
remove routes, and nothing here adds one. A session a brief started chooses only among the routes that brief gives
it, or its own route where it gives none. Then choose for the task in front of you, from every route left:

- **What the task demands.** Its complexity, how much open judgment it needs and what a miss costs: whether an
  objective check catches a wrong result, or it reaches review, the user or production.
- **Quality at the effort you would run.** Read each candidate's rows in the
  [comparison](model-routing-2026-12.md#comparison) and
  [additional effort options](model-routing-2026-12.md#additional-effort-options-and-models) at that effort, not its
  best row: some families lose little below their top effort and others fall steeply. Treat a score as a threshold
  the task needs, not a ranking to top or a ratio to maximize. Compare rows only within one benchmark version: a
  reweighted index shifts every model's score, so a row from a newer version is not comparable with an older one.
- **Tooling and reach.** The harness, tools, modalities and context length the step needs
  ([strengths, limitations and use cases](model-routing-2026-12.md#strengths-limitations-and-use-cases)). Read
  context and effort limits from the harness's own docs: a harness can cap below the provider API.
- **Latency.** Whether someone waits on the result or other work is blocked behind it.
- **Total cost through verification.** The route's own cost plus the checks, retries and review its likely misses
  cause. A cheap route that a stronger model must verify or redo can cost more than the stronger route alone; a
  costly route on a mechanical slice with an objective check buys nothing.

The choice holds when you can say what the task needs, which candidates meet it and why this one over the next
best. If every launch from a pool lands on the same route whatever the task, that is habit: recheck against the
rows. No family, tier or price is preferred by default, and a route the user praised for one kind of work is one
candidate among the eligible for the rest. Record such a remark in setup as what it states: praise or permission
adds or keeps a candidate, only a stated limit removes others and only a stated order ranks them.

## What to check before selecting a route

[Which harness, model and effort](../.agents/skills/launch/SKILL.md#which-harness-model-and-effort) owns the ordered
launch gate sequence (eligibility and budget, then ranking and fallback) and
[startup readback](../.agents/skills/launch/reference.md#verifying-placement-and-receipt-at-startup) is the final
post-launch check. Before committing a route or editing `local/Laima/setup.md`, check these routing factors:

- **Eligibility, boundaries and effective effort.** Separate models configured in an installed harness under an
  authorized account from API-only, third-party or unverified endpoints. Check that the route supports required
  modalities (text, image, PDF, audio, video), context length and tools. Check the actual host's region, retention and
  training terms for the data and billing tier. Keep billing and data boundaries explicit: do not cross silently from a
  subscription pool onto a paid API key, from a paid no-training tier onto a free or contributor training-eligible
  tier, or onto a third-party host with unverified retention or region terms. When an effort is explicitly requested,
  verify before selection that the exact harness, host and model deliver it effectively — not merely an accepted flag,
  lower-bucket alias or echoed label.
- **Role shape, effort and independence.** Start from the role's **Suited to** section and the table below. Optimize
  for completed, accepted work through verification and retries, not headline list price, streaming speed or composite
  ratios. Pick an observable `Raise when` condition rather than escalating to `max` by habit. For reviews, verify
  independence against all actual authors including children; another harness or account on the same model family is
  still the same family.
- **Capacity, exemptions and fallback.** Check live headroom before paid-pool, `xhigh`/`max` or pool-switching
  launches, and walk the configured fallback order or hold and ask when no route qualifies (§ Capacity and fallback).
- **Cross-harness effort translation.** Translate the selected effort to the target harness's flag (§ Harness effort
  translation) without assuming cross-provider label equivalence.

## What usual and raised choices optimize

Examples for the [Roles table](../templates/setup.md#roles); pick a failure a trial can expose and a concrete reason to
raise:

| Work | Optimize for | A reason to try the raised choice |
|---|---|---|
| Laima or [lead](../roles/lead.md) | Accurate records, instruction following and verified handoffs across steps | Conflicting reports leave a consequential integration decision open |
| [Worker](../roles/worker.md) planning, or [advisor](../roles/advisor.md) | Useful challenge and fast turnaround while decisions can still change | A migration, security boundary or public contract has no safe reversal |
| [Worker](../roles/worker.md) making a change | End-to-end time and cost through passing tests and review | A fix must preserve an invariant across concurrent writers or schemas |
| [Worker](../roles/worker.md) investigating or researching | Coverage, traceable citations and required document/media reach | Sources disagree and the task now needs causal analysis |
| [Fast worker](../roles/fast-worker.md) | Latency and cost on mechanical slices with an objective check | The check fails twice or the slice needs judgment |
| [Reviewer](../roles/reviewer.md) | Independent detection of real defects across another model family | A missed defect could corrupt data or expose another tenant |

Check advisor independence and tool requirements separately in `roles/advisor.md` and the brief.

## Harness effort translation

Effort labels (`none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`, `persistent`) are not a uniform
cross-provider scale. Three differences break 1:1 translation:

- **Supported sets differ by model:** some models cap below `max`, reject `none` or intermediate levels (`medium`,
  `xhigh`), map several labels onto one internal bucket, or add separate modes (for current per-model sets and API
  defaults see the [December 2026 model catalog](model-routing-2026-12.md#model-catalog)). Check the exact endpoint:
  a plan endpoint can alias an unsupported effort that the raw API rejects (for example `glm-5.3` accepts only
  `low`/`high`/`max` on direct API and OpenCode Go, while Z.ai Coding Plan aliases `medium` to `high` and `xhigh` to
  `max`).
- **Omitted defaults differ:** omitting effort can run a model at `medium`, `high` or `max`, or inherit saved harness
  state. Pass the effort explicitly on every worker launch.
- **Downgrade effects vary:** lowering effective effort can reduce cost, while capability drops gently on some families
  and steeply on others ([comparison](model-routing-2026-12.md#comparison)). Stepping across labels that alias the same
  internal bucket (such as `xhigh` to `high` on `deepseek-flash`) changes neither effective effort nor cost; compare
  measured total cost through verification and retries rather than assuming savings from the flag name.

Each harness adapter owns full launch mechanics; use this lookup to translate flags and find live per-model caps:

| Harness | Effort flag | Live cap / syntax check | Translation notes |
|---|---|---|---|
| [Claude Code](../adapters/harnesses/claude-code.md#launch-with-a-brief) | `--effort <level>` | `claude --help` (`low`–`max`) | Effort scales thinking tokens sharply; verify actual model version behind aliases. |
| [Codex CLI](../adapters/harnesses/codex.md#launch-with-a-brief) | `-c model_reasoning_effort=<level>` (Orca: `--effort`) | `~/.codex/models_cache.json` `supported_reasoning_levels` | `-c` is deprecated in `--help` yet still the CLI flag; levels vary by model (`low`–`persistent`). |
| [Antigravity CLI](../adapters/harnesses/agy.md#launch-with-a-brief) | `--model <id> --effort <level>` | `agy --help` (`none`–`max`); `agy models` per model | Pass the unsuffixed model ID; mixing a suffixed ID with `--effort` is unverified. |
| [OMP](../adapters/harnesses/omp.md#launch-with-a-brief) | `--thinking <level>` (Orca: `--effort`) | `omp --help` (`off`, `minimal`–`persistent`, `auto`); `omp models` | `off` depends on `compat.reasoningDisableMode`; helper `modelRoles` stay separate unless pinned. |
| [FreeHand](../adapters/harnesses/freehand.md#launch-with-a-brief) | `--effort <level>` | `freehand --help`; `freehand check` | Rejects unsupported efforts with exit 2; transforms supported levels per provider and host. |

Distinguish tier-derived caps from explicit user requests before selecting a route:

- **Tier-derived or fallback effort:** when applying a setup row's tier or fallback to an otherwise eligible model with
  a lower ceiling, cap at that model's max
  ([launch item 3](../.agents/skills/launch/SKILL.md#which-harness-model-and-effort)).
- **Explicitly requested effort:** verify before selection that the exact harness, host and model deliver that
  effective effort — not merely a CLI or API flag that accepts an alias (for example `deepseek-flash` mapping `xhigh`
  to `high`), silently clamps, or echoes the requested label. If effective support is absent, mapped lower or
  unverified on that exact route, hold the conflicting step and ask rather than committing or capping silently
  ([launch item 1](../.agents/skills/launch/SKILL.md#which-harness-model-and-effort);
  [When a row does not hold](../.agents/skills/launch/reference.md#when-a-row-does-not-hold)). Keep
  [startup readback](../.agents/skills/launch/reference.md#verifying-placement-and-receipt-at-startup) as the final
  post-launch check, never a substitute for pre-selection eligibility.

## Capacity and fallback

- **Subscriptions vs. APIs:** subscription windows fail on burn rate, concurrency, spend caps and reset times (high
  verbosity still drains windows faster); pay-per-token APIs fail on cache writes/reads, long-context cliffs, peak
  windows, tool fees and retry loops. A benchmark's dollars per task do not measure subscription headroom. On shared
  multi-model subscriptions with per-model allowance denominators, compare actual list-rate burn divided by each
  model's denominator rather than denominator size alone: a model with a larger nominal denominator still drains
  shared allowance faster over long multi-turn sessions when its cache-read or output rate is much higher.
- **Open-weight host fidelity:** the same open-weight model can vary sharply in accuracy, error rate and retention
  across inference providers (for example quantization or serving-stack regressions on third-party routers). Verify
  endpoint accuracy, data terms and cache behavior before switching away from a curated or first-party host on price
  alone.
- **Local open-weight models (VRAM fit and fail-closed locality):** local self-hosted models trade frontier reasoning
  ceiling for zero marginal token cost and strict data locality. Architecture governs consumer-GPU fit: small-active
  MoEs tolerate host-RAM layer spill far better than dense ~30B models, whose decode speed collapses once weights spill
  off VRAM; verify live loaded-model identity, GPU contention and context headroom before dispatch. Never fall back
  silently from a local-only data boundary onto a cloud route.
- **Scoped spend-check exemptions:** if `local/Laima/setup.md` § Roles explicitly exempts one paid route from the
  manual spend check, [launch item 2](../.agents/skills/launch/SKILL.md#which-harness-model-and-effort) skips that
  check for that route alone. Provider caps still apply, and a different paid fallback requires its own budget check;
  the exemption does not travel with the task.
- **Fallback order:** walk only the row's
  [configured fallback order](../.agents/skills/launch/reference.md#fallback-when-a-pool-runs-short). Keep
  pool-shortfall fallbacks across independent billing or quota buckets rather than falling back to another model on the
  same rate-limited subscription bucket. When no eligible entry qualifies, or a requirement conflicts, hold and ask
  under [When a row does not hold](../.agents/skills/launch/reference.md#when-a-row-does-not-hold).

## Evaluating a change and keeping evidence fresh

Before changing `local/Laima/setup.md` § Roles on a benchmark claim, recheck the provider's current pricing/terms and
installed harness support. Evaluate candidate routes on the same tasks from the same starting state with the same
tools, acceptance checks and a case that a plausible wrong answer fails. Record harness, host, model and effort, and
compare accepted results, missed defects, wall-clock time and total spend or quota through retries and independent
verification. A faster output stream can still finish slower when it emits more tokens or triggers rework.

Keep dated snapshots immutable once superseded: add the new dated file with source date, matched configurations,
billing terms, corrections and limits together, and update the links here and in `README.md`.
