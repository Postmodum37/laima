# Model routing guidelines

Static routing guide for Primary and every session that chooses a route (Leads, workers and other-route helpers;
leaf helpers staying on their session's own route do not re-route). Read this guide in full alongside
`local/Laima/setup.md` § Roles, and print only the eligible candidates' blocks from the dated snapshot
([December 2026 report](model-routing-2026-12.md)) rather than loading it whole. `local/Laima/setup.md` owns which routes are eligible and wins
wherever it fixes a choice; nothing here grants spend, access or consent.

## Decision order

1. **Eligibility first (non-negotiable).** Start from the matching step row in `local/Laima/setup.md` § Roles (else the
   role row; for spawned sessions, only the eligible routes quoted in their brief). An empty, missing or conflicting row
   holds and asks rather than borrowing another role's. Filter out routes blocked by `AGENTS.md` § Authority (privacy,
   per-model retention/ZDR and data terms — check the exact model ID, not just the provider), project pins, required
   tools/modalities, review independence (`core/verification.md`), or budget/spend guards. Before a launch on a paid
   pool or at `xhigh`/`max`, check the pool's live headroom (multiplexer usage view, else harness adapter § Remaining
   usage), unless `setup.md` exempts that route.
2. **Respect explicit overrides.** User's pick, unexpired `Today's rule`, or a project pin decides in that order;
   otherwise use the Raised cell when its condition holds, else Usual.
3. **Choose among remaining routes for this task — not habit.** Print the snapshot's comparison table and each eligible
   candidate's block by API ID, alias or `<provider>/<id>`, and read its provider's and router's bullets in
   [Provider and router terms](model-routing-2026-12.md#provider-and-router-terms):

   ```sh
   f=docs/model-routing-2026-12.md; sed -n '/^## Comparison/,/^## Models/p' "$f"
   for id in <api-id> <api-id>; do awk -v id="$id" 'BEGIN{b=id; sub(/.*\//,"",b)}
     /^##/{p=/^### /&&(index($0,"`" id "`")||index($0,"`" b "`"))} p' "$f"; done
   ```

   Judge the row **at the actual effort it will run**, not its best row: some families drop steeply below
   `high`/`xhigh`, while blind `max` often multiplies cost and latency for small or no score gains, more timeouts, or
   lower PR-rubric and non-hallucination scores than explicit `medium`/`high`.
   - **Match sub-evals to the job:** terminal test-pass scores do not guarantee maintainer-mergeable PR quality (and
     agent scaffolds shift pass rates by several points), unverified research and review need strong non-hallucination
     at the actual effort separate from parametric recall, advertised context windows do not guarantee long-context
     synthesis, and interactive latency tracks time to first *answer* token (`TTFAT`), not raw `TTFT` on thinking
     models.
   - **Optimize total verified cost:** pick the route that meets difficulty, tooling and latency at the lowest **total
     cost through verification and retries**. Within the same provider and modality set, skip strictly dominated rows
     (lower AA at higher cost) unless retention, safeguard or speed exceptions apply. Never let spare capacity alone
     pick a weak route, and never treat a benchmark score as a ranking to maximize past what the task needs.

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
- **Explicitly requested effort:** verify the exact harness, host and model actually deliver it. Some models and plans
  silently run another level; the model's block names those known. If unsupported or remapped, hold and ask instead of
  silently capping.

## Capacity, host fidelity and fallback

- **Subscriptions vs. APIs:** subscriptions fail on window burn rate and concurrency; APIs fail on cache reads/writes
  (often 60%–90% of multi-turn agentic spend), long-context cliffs and retry loops. On shared subscriptions, compare
  real burn relative to each model's quota denominator; on multi-host routers, preserve session stickiness (cold host
  switches, manual provider ordering or expired TTLs can multiply task cost several-fold at identical token rates).
- **Open-weight host fidelity and router ZDR:** accuracy, tool-calling reliability, cache hit rate and retention vary
  sharply across inference hosts for the same weights, and serving defects can hide behind `0%` HTTP error rates and
  normal tool-calling scores (truncating or looping deep reasoning, or regressing tool calling on fast tiers). Router
  "ZDR" directories can also include safety-retention endpoints that may retain prompts (sometimes unflagged) unless
  strict ZDR-only is enforced; verify end-to-end reasoning fidelity, cache hit rate and exact endpoint retention terms
  before pinning a cheap or fast host.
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
[model-routing-2026-12.md](model-routing-2026-12.md): one comparison table, one block per API ID, and one bullet per
provider or router. When refreshing, verify current pricing, terms and harness support firsthand, keep every fact about
a model in its block, and leave out one account's own budgets, quotas and trials (`local/Laima/`). Within the month, refresh the current snapshot; after it, add a new dated
file, leave the old one unchanged, and update the links here and in `README.md` (everything else points to this guide).
