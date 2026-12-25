# Model routing guidelines

Static routing guide for Primary and every session that chooses a route (Leads, workers and other-route helpers;
leaf helpers staying on their session's own route do not re-route). Read this guide in full alongside
`local/Laima/setup.md` § Roles, and search the dated snapshot [December 2026 report](model-routing-2026-12.md) for
eligible candidates rather than loading it whole. `local/Laima/setup.md` owns which routes are eligible and wins
wherever it fixes a choice; nothing here grants spend, access or consent.

## Decision order

1. **Eligibility first (non-negotiable).** Start from the matching step row in `local/Laima/setup.md` § Roles (else the
   role row; for spawned sessions, only the eligible routes quoted in their brief). An empty, missing or conflicting row
   holds and asks rather than borrowing another role's. Filter out routes blocked by `AGENTS.md` § Authority (privacy,
   per-model retention/ZDR and data terms — check the exact model ID, not just the provider), project pins, required
   tools/modalities, review independence (`core/verification.md`), or budget/spend guards.
2. **Respect explicit overrides.** User's pick, unexpired `Today's rule`, or a project pin decides in that order;
   otherwise use the Raised cell when its condition holds, else Usual.
3. **Choose among remaining routes for this task — not habit.** Search (`grep` or targeted read)
   [model-routing-2026-12.md](model-routing-2026-12.md) by display name and API ID for each eligible candidate's
   [Comparison](model-routing-2026-12.md#comparison) rows **at the actual effort it will run** (not its best effort row
   — some families drop steeply below `high`/`xhigh`, while blind `max` often multiplies cost and latency for small or
   no score gains and more timeouts than explicit `medium`/`high`), and read the matching full bullet in
   [Role fit and gotchas](model-routing-2026-12.md#role-fit-and-gotchas) and each candidate provider's full bullet in
   [Billing and data terms](model-routing-2026-12.md#billing-and-data-terms) instead of loading the entire snapshot up
   front. Pick the route that meets the task's difficulty, tooling and latency at the lowest **total cost through
   verification and retries**. Within the same provider and modality set, skip strictly dominated rows (lower AA at
   higher cost) unless retention, safeguard or speed exceptions apply. Never let spare capacity alone pick a weak route,
   and never treat a benchmark score as a ranking to maximize past what the task needs.

## What each role optimizes

| Role | Optimize for | Good reason to raise |
|-|-|-|
| Laima / `lead` (`core/delegation.md`) | Accurate records, instruction following, verified handoffs | Conflicting reports leave a consequential integration call open |
| `worker` (plan) | Sharp challenge and fast turnaround while design can change | Migration, security boundary or public contract with no safe rollback |
| `worker` (build) | End-to-end time and cost through passing checks and review | Concurrency, schema or cross-service invariant under risk |
| `worker` (investigate / research) | Coverage, traceable citations, required media/doc reach | Disagreement across sources requiring deep causal analysis |
| `fast-worker` | Low latency and cost on mechanical slices with an objective check | Objective check fails twice or slice turns out to need judgment |
| `reviewer` (`core/verification.md`) | Independent defect detection, from another model family where available | Missed defect could corrupt data, lose money or leak tenant data |

## Cross-harness effort translation

Effort labels (`none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`, `persistent`) are not equivalent across
providers, and omitted defaults vary by harness. Pass effort explicitly on every worker launch.

| Harness | Effort flag | Check live caps | Notes |
|-|-|-|-|
| [Claude Code](../adapters/harnesses/claude-code.md#launch-with-a-brief) | `--effort <level>` | `claude --help` (`low`–`max`) | Scales thinking tokens sharply; verify actual model behind aliases. |
| [Codex CLI](../adapters/harnesses/codex.md#launch-with-a-brief) | `-c model_reasoning_effort=<level>` (Orca: `--effort`) | `~/.codex/models_cache.json` | Levels vary by model (`low`–`persistent`). |
| [Antigravity CLI](../adapters/harnesses/agy.md#launch-with-a-brief) | `--model <id> --effort <level>` | `agy --help`; `agy models` | Pass unsuffixed model ID when setting `--effort`. |
| [OMP](../adapters/harnesses/omp.md#launch-with-a-brief) | `--thinking <level>` (Orca: `--effort`) | `omp --help`; `omp models` | Helper `modelRoles` stay separate unless pinned. |
| [pi](../adapters/harnesses/pi.md#launch-with-a-brief) | `--thinking <level>` | `pi --help`; footer after start | Unknown or unsupported levels run at another one; read it back. |
| [FreeHand](../adapters/harnesses/freehand.md#launch-with-a-brief) | `--effort <level>` | `freehand --help`; `freehand check` | Exits 2 on unsupported efforts. |

- **Tier-derived or fallback effort:** cap at the eligible model's maximum supported level.
- **Explicitly requested effort:** verify the exact harness, host and model actually deliver it (not an alias that
  silently remaps it, e.g. `deepseek-flash` clamping `xhigh` to `high`, or Z.ai Coding Plan aliasing `medium` to
  `high`). If unsupported or remapped, hold and ask instead of silently capping.

## Capacity, host fidelity and fallback

- **Subscriptions vs. APIs:** subscriptions fail on window burn rate and concurrency; APIs fail on cache writes,
  long-context cliffs and retry loops. On shared subscriptions, compare real burn relative to each model's quota
  denominator.
- **Open-weight host fidelity:** accuracy, tool-calling reliability and retention vary sharply across inference routers
  for the same weights. Verify host quality and data terms before switching on price alone.
- **Local models:** small-active MoEs tolerate RAM spill better than dense models; verify loaded weights and context
  headroom before dispatch, and never fall back silently from a local-only data boundary to a cloud route.
- **Safeguard fallbacks:** classifier fallbacks can downgrade a flagship model by generations mid-session, and
  third-party evals that impute a prior model can mask those refusals. Treat recurring fallbacks in a domain as a
  routing disqualifier for that domain and switch to an unaffected eligible model or family rather than running on the
  downgraded fallback.
- **Fallbacks:** walk only the row's configured fallback order across independent quota buckets; hold and ask when no
  eligible route qualifies.

## Keeping routing guidelines current

Volatile specs, API IDs, prices and benchmark scores live in the dated snapshot
[model-routing-2026-12.md](model-routing-2026-12.md) ([catalog](model-routing-2026-12.md#model-catalog) ·
[comparison](model-routing-2026-12.md#comparison) · [role fit](model-routing-2026-12.md#role-fit-and-gotchas) ·
[billing](model-routing-2026-12.md#billing-and-data-terms)). When refreshing benchmarks or models, verify current
pricing, terms and harness support firsthand. Within the month, refresh the current snapshot; after it, add a new dated
file, leave the old one unchanged, and update the links here and in `README.md` (everything else points to this guide).
