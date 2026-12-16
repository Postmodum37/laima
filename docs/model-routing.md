# Choosing a model and effort

Use this guide to propose a role or step in `local/Laima/setup.md` § Roles or compare alternatives. For a launch,
[Which harness, model and effort](../.agents/skills/launch/SKILL.md#which-harness-model-and-effort) applies the user's
choice, project constraints, budget and consent under [Authority](../AGENTS.md#authority). A recommendation grants
no access or spend.

For candidates and tradeoffs see the [December 2026 report](model-routing-2026-12.md). For numbers or disputed
claims see the [comparison](model-routing-2026-12.md#comparison) or [corrections](model-routing-2026-12.md#corrections).

## Which routes can do the work?

Compare the whole route. A different host, account or effort can change the answer.

- **Access.** Separate what the installed harness can use under an authorized account from what would require
  new credentials or another endpoint. A catalog entry alone leaves access unverified. A native provider can
  bill by API. Check the actual host's region, retention and training terms for the data and billing tier.
- **Capability.** Can the session read the required formats, reach the evidence and run the acceptance checks?
  For effort translation, use the installed model's supported levels and the [harness adapter](../adapters/harnesses/).
  The same label can select different reasoning budgets or leave helpers on separate settings. Compare the
  model and effort at [startup](../.agents/skills/launch/reference.md#verifying-placement-and-receipt-at-startup).
- **Capacity.** For subscriptions compare remaining windows, concurrency and time to reset. For API routes
  estimate the full loop, including cache writes and reads, long prompts, tool fees and retries. A benchmark's
  dollars per task say little about remaining subscription capacity.

## What should the usual and raised choices optimize?

Start from the role's **Suited to** section. Pick a failure the trial can expose and a condition for raising effort
or changing models. Examples for the [Roles table](../templates/setup.md#roles) follow.

| Work | Compare | A reason to try the raised choice |
|---|---|---|
| Laima or [lead](../roles/lead.md) | Accurate records and verified handoffs across steps | Conflicting reports leave a consequential integration decision open |
| [Planner](../roles/planner.md) or [advisor](../roles/advisor.md) | Useful challenge while a decision can still change | A migration or public contract has no safe reversal |
| [Builder](../roles/builder.md) | Time and cost through passing tests and review | A fix must preserve an invariant across concurrent writers |
| [Investigator](../roles/investigator.md) or [researcher](../roles/researcher.md) | Coverage and traceable citations on a bounded sample | Sources disagree and the task now needs causal analysis |
| [Reviewer](../roles/reviewer.md) | Independent detection of a known defect with few false alarms | A missed defect could expose another tenant's data |

For review, check actual authors including children. Changing accounts or harnesses leaves the model family
unchanged. Check advisor requirements separately in the role and brief.

## Would the fallback still qualify?

Consider a paid route with an explicit manual spend exemption in setup § Roles. Under
[launch item 2](../.agents/skills/launch/SKILL.md#which-harness-model-and-effort) that check can be skipped for
that route alone. Provider caps still apply. If the pool runs short, a different paid fallback needs its own
budget assessment. The exemption does not travel with the task.

Use the [configured fallback order](../.agents/skills/launch/reference.md#fallback-when-a-pool-runs-short).
For a conflicting requirement or no eligible alternative see
[When a row does not hold](../.agents/skills/launch/reference.md#when-a-row-does-not-hold).

## What would justify a change?

Compare the same tasks from the same starting state with the same tools and acceptance checks. Include a case
that a plausible wrong answer fails. Record host, model, effort and harness, then compare accepted results,
missed defects, elapsed time and total spend or quota through retries and independent verification. A faster
stream can still produce a slower result if the model emits more tokens or needs repairs.

Before relying on dated evidence, recheck the relevant provider terms, benchmark effort and installed support.
For a new comparison, keep the old report dated. Link its successor here and in the README, with the source date,
matched configurations, corrections and limits together. Keep account choices and grants in the private setup.
