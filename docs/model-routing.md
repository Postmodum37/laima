# Model and effort routing

How to choose models, reasoning efforts, escalation rules and fallbacks for Laima roles from the providers and
harnesses a user already has available.

**Authority and scope.** `local/Laima/setup.md` § Roles, `local/Laima/user.md`, project notes and root `AGENTS.md`
§ Authority win over this guide. The local owner controls which providers and accounts are available, what data may
leave the machine, spend and quota policy, costly-route consent and concrete role assignments. This document
prescribes no global defaults, weakens no local rule and changes no provider settings.

- For exact launch flags, supported effort values and live quota commands, read each tool's adapter under
  `adapters/harnesses/`.
- For the dated December 2026 cross-provider comparison, primary source links, confidence ratings, corrections and
  reconciled disagreements, read [`docs/model-routing-2026-12.md`](model-routing-2026-12.md).

## Four distinctions

Apply these four distinctions before comparing rows or copying a recommendation into `local/Laima/setup.md`.

### 1. Available vs. hypothetical

A model listed in a benchmark or provider catalog is not automatically usable or authorized for a task. Keep three
categories separate:

- **Configured in an installed harness:** models the user's installed Laima harnesses (`claude`, `codex`, `agy`,
  `omp`, `freehand`) can launch, authenticate against and verify today under the user's existing accounts or servers.
- **API-only, third-party or custom-endpoint:** models reachable only by adding an API key, third-party inference host
  or custom base URL (for example via `omp` `models.yml` or `freehand --api-base`). Treat each host as a distinct
  route with its own latency, error rate, caching, retention and geographic terms.
- **Unverified, deprecated or hypothetical:** secondary-report entries whose exact model ID, host, pricing or
  availability has not been confirmed against primary docs or live harness catalogs.

Never substitute an unconfigured provider, third-party host or custom endpoint silently when a configured pool is
missing or short (`launch` § Which harness, model and effort).

### 2. Harness / subscription vs. pay-per-token API

Public benchmark cost-per-task tables are calculated from API list prices per million tokens. They do not measure
subscription plans, and the two billing models fail in different ways:

- **Subscriptions and plan windows** (such as Claude Code 5-hour/weekly windows, Codex/ChatGPT usage or window limits,
  Antigravity CLI plan buckets): the binding constraints are window burn rate, concurrency caps, spend ceilings and
  wall-clock latency. High-verbosity reasoning still hurts because it drains quota windows faster, even when marginal
  dollar price is zero.
- **Pay-per-token APIs:** headline input/output list prices are only part of the bill. Prompt-cache read discounts,
  cache-write multipliers, long-context pricing cliffs, peak-hour surcharges, tool-call charges (search, containers)
  and retry loops frequently dominate total spend.
- **Data-use and retention defaults differ by tier:** free tiers and discounted contributor modes can allow model
  training on prompts and outputs, while specific flagship models or endpoints can carry minimum retention periods or
  regional surcharges. Check provider terms before routing sensitive project code there.

Never cross billing boundaries silently (for example from a subscription pool onto a paid API key, or from a paid
no-training tier onto a free training-eligible tier). Put explicit policy in `local/Laima/setup.md`.

### 3. Actual model effort vs. harness effort translations

Effort labels (`low`, `medium`, `high`, `xhigh`, `max`) are not a uniform cross-provider scale, and harnesses
translate flags differently:

| Harness | Effort flag / setting | Translation and verification notes |
|-|-|-|
| Claude Code | `--effort <low\|medium\|high\|xhigh\|max>` | Adapter: `adapters/harnesses/claude-code.md`. Effort scales thinking tokens sharply on workhorse models too. |
| Codex CLI | `-c model_reasoning_effort=<level>` (Orca: `--effort`) | Adapter: `adapters/harnesses/codex.md`. Valid levels (`low`, `medium`, `high`, `xhigh`, `max`, `ultra`, `persistent`) vary by model per `~/.codex/models_cache.json` `supported_reasoning_levels`. |
| Antigravity CLI (`agy`) | `--model <id> --effort <level>` | Adapter: `adapters/harnesses/agy.md`. Pass the unsuffixed model ID and cap `--effort` to what `agy models` supports for that model. |
| OMP (`omp`) | `--thinking <off\|minimal\|low\|medium\|high\|xhigh\|max>` (Orca: `--effort`) | Adapter: `adapters/harnesses/omp.md`. `off` depends on provider `compat.reasoningDisableMode`; helper roles (`modelRoles`) keep separate levels unless pinned at launch. |
| FreeHand (`freehand`) | `--effort <level>` | Adapter: `adapters/harnesses/freehand.md`. Rejects unsupported efforts with exit 2 and transforms supported levels per provider and host. |

Do not assume a benchmark's effort label maps 1:1 to a harness flag or produces the same quality drop across
families. Lowering effort can cut cost by 5×–13× while also dropping benchmark scores sharply (see
[`docs/model-routing-2026-12.md`](model-routing-2026-12.md#explicit-corrections-and-unsupported-claims)). Verify the
effective model and effort via startup readback (`launch/reference.md` § Verifying placement and receipt at startup).

### 4. Benchmark task vs. real agent cost

Composite benchmark cost and time per task are useful screening leads, not predictions of real Laima task cost:

- **List price per 1M tokens misleads:** two models with identical input/output rates can differ several-fold in task
  cost and duration when one emits far more output or thinking tokens, or uses a denser tokenizer.
- **Raw streaming speed (`tok/s`) misleads:** a fast-streaming verbose model can take longer per task than a slower,
  terse model.
- **Derived ratios (`Intelligence / $`, `Intelligence / Min`) are not rankings:** dividing an ordinal composite score
  by dollars or minutes treats a 1-point gain at the bottom of the scale as equal to a 1-point gain near the frontier,
  and rounding small dollar costs distorts cheap rows.
- **Multi-turn loops flip single-turn winners:** over 15–20+ tool turns, repeated context reads, cache-read rates,
  cache-write multipliers, long-context cliffs (such as >100K or >272K input tokens), compaction resets and test/fix
  retries dominate. A cheaper model that fails verification and triggers rework can cost more than a stronger model
  that passes on the first try.
- **Measure real tasks under your own harness:** when evaluating two candidates for `local/Laima/setup.md`, compare
  completed, accepted tasks on the same harness with retries, cache writes, cache reads, tool fees and wall-clock time
  recorded.

## Role routing criteria

Choose models and efforts by role shape from the user's available providers, not from a universal leaderboard. Each
role's general requirements live in `roles/<role>.md` § Suited to; concrete assignments live in
`local/Laima/setup.md` § Roles.

| Role or step | What matters most | Usual tier and effort shape | Escalate (`Raise when`) |
|-|-|-|-|
| Laima (coordinator) | Reliable instruction following, record/log discipline, verification over trust | Capable model at balanced/medium-to-high effort; avoid small budget models (in fixtures they skipped records and did worker jobs) | Raise only on complex multi-workstream recovery or high-stakes coordination |
| `planner` | Strong reasoning, fast interactive turnaround, concise tradeoff clarity | Frontier or strong reasoning model at medium-to-high effort | Open architecture, security/auth/data/payments/concurrency risk, or cross-repo contracts |
| `builder` | High code accuracy, low multi-turn cache cost, controlled verbosity, in-harness review route | Strong coding workhorse at medium or high effort; reserve max/frontier cost for hard bugs | Cross-cutting invariants, risky migrations/concurrency, or a flat checkpoint after retry |
| `lead` | Multi-step judgment, synthesis, strict child verification, doing tight work directly | Strong model at high effort; delegate sweeps and slices to cheaper quoted child pools | High-risk integration or multi-slice failure; do not downgrade the lead just to match children |
| `investigator` (bounded sweep) | Fast read-only scanning, exact file:line citations, low per-call cost | Small/workhorse tier at medium effort | Single high-effort slice retry on coverage or citation miss; escalate to full investigator on conflicting causes |
| `investigator` (root cause) | Causal reasoning across competing hypotheses, harness tool reach to logs/systems | Strong reasoning model in the harness whose tools reach the target systems | Ambiguous production failures, security incidents or non-reproducible race conditions |
| `researcher` (bounded gatherer) | Web/doc reach, fast collection, faithful dated citations | Small/workhorse tier at medium effort with required search tools | Single high-effort slice retry on missing counter-search or citation gap |
| `researcher` (synthesis / high stakes) | Low hallucination rate, strong primary-source discipline, native multimodal/long context for PDFs/media | Strong model with web access; prefer flat long-context or low-hallucination options when reading large primary sources | Consequential architecture, security or vendor-commitment decisions |
| `reviewer` | Defect detection, cold independence, different failure modes from the author | Strong model from a **different model family** than the author, medium-to-high effort | High-risk changes or two-provider reviews (`workflows/review.md`) |
| `advisor` | Fast analytical challenge while the main's next decision can still change | Strong model on another permitted provider than the main session; favor fast turnaround | High-consequence checkpoints where missing an assumption is expensive |

### Escalation criteria

Raise a role's tier or effort only on an observable condition (`local/Laima/setup.md` § Roles `Raise when`), not by
habit:

- **Scope or consequence triggers:** open design choices, authentication, authorization, tenancy, stored data or
  migrations, payments, concurrency, external API/wire contracts, or irreversible operations.
- **Context or modality triggers:** inputs requiring native video/audio/large-PDF inspection or context lengths that
  cross a pricing cliff on the usual model (for example >100K on Claude Haiku 5.5 or >272K on OpenAI GPT-6 models).
- **Progress triggers:** a single bounded retry missed coverage/citations, or a builder/lead hit a flat checkpoint
  with no new passing test or verified item (`launch/reference.md` § Checkpoint restart).
- **Avoid blind `max` escalation:** on verbose workhorse models, jumping to `max` can multiply cost and wait time far
  more than stepping up one model tier at medium or high effort. Conversely, do not downgrade effort expecting
  unchanged quality without checking how steeply that model's capability falls with effort.

### Checks before relying on a route

Run these checks during `set-up` and before `launch` commits scarce capacity:

1. **Live harness support:** verify the exact model ID and effort level exist in the installed harness (`agy models`,
   `~/.codex/models_cache.json`, `omp models`, `claude --help`, `freehand check`) and verify effective settings on
   startup readback.
2. **Live quota and headroom:** before paid-pool or `xhigh`/`max` launches, and before switching pools, read remaining
   usage through the harness adapter § Remaining usage (`claude -p "/usage"`, Codex `account/rateLimits/read`,
   `agy usage --json`, `omp usage` / server health, `freehand status` plus verified account proxy). Never commit
   scarce capacity on missing or stale readings.
3. **Billing, cliffs and data policy:** check whether the route crosses a pricing cliff, peak-hour window, cache-write
   charge, regional surcharge, retention minimum or training-eligible tier; prefer fresh checkpoint restarts over
   replaying huge stale transcripts.
4. **Independence and cost guard:** verify that a reviewer or advisor uses a different model family than actual
   authors (including children — a different harness or account on the same family is not a second family), and honor
   `local/Laima/setup.md` § Roles `Costliest models / efforts` consent rules.

### Fallback criteria

When a selected pool is running short, unavailable or ineligible (`launch/reference.md` § Fallback when a pool runs
short and § When a row does not hold):

- **Walk the configured order:** take the first eligible entry in the row's fallback column (`a -> b`) that satisfies
  authority, project rules, `roles/<role>.md` § Suited to, independence, provider limits and budget.
- **Preserve the capability floor:** use the fallback entry's stated effort when given; otherwise keep the step's
  tier (capped at the fallback model's max) without silently dropping capability below the role's requirement.
- **Preserve review independence:** if the usual cross-family reviewer pool is short, fall back to another permitted
  non-author family first; fall back to a fresh session on the author's family only when `local/Laima/setup.md`
  explicitly allows it, and note that limitation in the review outcome.
- **Do not cross boundaries silently:** never substitute an unconsented costly model/effort, a paid API key for a
  short subscription window, a training-eligible free tier for private code, or a third-party host with unverified
  retention/region terms. Hold the step and ask the user when no eligible fallback qualifies.

## Keeping comparisons fresh

Model pricing, cache rules, effort levels and benchmark scores change faster than Laima's core workflows. Treat
[`docs/model-routing-2026-12.md`](model-routing-2026-12.md) as a dated baseline, not standing truth. Before changing
`local/Laima/setup.md` § Roles on a claim from a snapshot, check the primary provider pricing page and the installed
harness's model list, and record observed task outcomes when testing a new route.
