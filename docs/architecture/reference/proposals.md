# Proposals, borrowed ideas and review lessons

Historical, 2026-12-15. Ideas weighed for Laima from other agent toolkits, the fifteen proposals filed as issues #13
to #27, and what a review of PR #12 taught. Issue states are as of that date (all open, none commented); check the
tracker for their current state. None of this is a rule: a proposal becomes one only through `authoring` with an
observed miss.

The problems behind them, as observed at the time: coordinator sessions filling context from repeated screen polling
and from reading whole worker reports; long prose task timelines; large always-loaded startup files with rules
repeated in prose rather than enforced; investigations that looped without an exit test; workers adding gates and
review rounds beyond their brief; catch-ups too technical to act on; and savings claims that were never measured.

A constraint applied to every proposal: Laima stays environment-agnostic. Core states the requirement; adapters say
how each harness or multiplexer meets it, and named tools appear only as examples.

## From pstack

pstack is a set of plain-Markdown agent skills and playbooks (https://github.com/cursor/plugins/tree/main/pstack).
Shared ground with Laima: plain Markdown, proof as the bar, reviewers from another model family, the smallest change,
and rules added only after a real miss. The difference: pstack serves one engineer's session and defaults to autonomy
(posting to chat and tickets itself, fanning out freely, trusting the earlier trail on resume); Laima is a
grant-based coordinator with one owner that checks every report and brings back only decisions.

| Rank | Idea | Source | Adaptation proposed | Became |
|-|-|-|-|-|
| 1 | A cap on repeated failed fixes plus a done test written up front | [principle-attack-the-premise](https://github.com/cursor/plugins/blob/main/pstack/skills/principle-attack-the-premise/SKILL.md), [autonomous-run](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/autonomous-run.md) step 1 | Each investigate brief states a checkable answer condition; after two failed attempts resting on one assumption, write it down and test it before retrying | #13 |
| 2 | "The bar in your kickoff is the whole bar" | [worker.md](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/worker.md) | Workers add no gate, check or review round beyond the brief; only a failing run or a user-facing bug blocks | #15 |
| 3 | One line per decision instead of prose timelines | [show-me-your-work](https://github.com/cursor/plugins/blob/main/pstack/skills/show-me-your-work/SKILL.md) (ts, phase, decision, why, evidence, result) | Keep the record header and Asked/Done when; replace the prose Timeline with short rows that restarts can scan | #16 |
| 4 | Pair every rule with what enforces it | [correct](https://github.com/cursor/plugins/blob/main/pstack/skills/correct/SKILL.md), [no-prose](https://github.com/cursor/plugins/blob/main/pstack/skills/no-prose/SKILL.md) | A table of rule → script or "judgment"; a rule that recurs becomes a check, then its prose goes | #14 |
| 5 | A catch-up written for a person | [ketchup](https://github.com/cursor/plugins/blob/main/pstack/skills/ketchup/SKILL.md) | Plain words, no hashes or paths unless needed to act, each decision makeable from the message alone | part of #16 |
| 6 | Back up any number before acting on it | [principle-explain-the-number](https://github.com/cursor/plugins/blob/main/pstack/skills/principle-explain-the-number/SKILL.md) | State beforehand which result changes the decision; record runs, spread and limits | cited in #20; bar in #23 |
| 7 | A clean pause and a resume that does not redo work | [pause-safely](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/pause-safely.md), [session-pickup](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/session-pickup.md) steps 2–3 | Before restart or compaction write intent, verified state, next step and owner per task; on restart compare done with pending, still checking live sessions | related to #19, #24 |
| 8 | A keep-filter for consolidation | [reflect](https://github.com/cursor/plugins/blob/main/pstack/skills/reflect/SKILL.md) | Keep a lesson only if it holds in six months, changes future behaviour and maps to an existing file; enforceable ones go to a backlog; edits wait for the user | none |

Not borrowed, and why:
- **Autonomy defaults** (posting to chat and tickets unasked): conflict with grant-based authority and posting rules.
- **Default parallel panels and an always-loaded router** (arena, swarm, interrogate, strongest-model routing): cost
  was the top pain; the cross-family reviewer already covers the panel idea. Worth keeping: a finding counts only once
  a run proves it.
- **"Trust the earlier trail, don't reverify"**: contradicts "what you observe beats any file". Keep only "don't redo
  finished work".
- **A tool-specific model table**: per-role routing already lives in setup.

The suggested first trial: add ideas 1 and 2 to the investigate guidance and replay one past looping investigation
from a fixture; pass if it finishes within the cap or stops with the assumption written and tested, without a worse
evaluation budget score.

## Issues #13 to #27

| # | Title | Proposal | Done when |
|-|-|-|-|
| 13 | Investigate: cap repeated checks on one assumption and replay a real loop as validation | After two checks on one assumption without new evidence, stop, write the assumption and what would test it | A seeded replay of an inconclusive investigation stops within two repeated checks; evaluation budget score not worse |
| 14 | Enforce workflow and role rules with check-core assertions and size caps; delete covered prose | Ratcheting size caps on the root file, workflows and roles; assertions for key rules; delete prose an assertion covers | check-core fails on an oversized or missing-phrase fixture; the startup set shrinks |
| 15 | Worker roles: the done test in the kickoff brief is the whole bar | One line in worker roles; anything beyond the bar goes in the report | The line is in each chosen role and enforced; a fresh-session case shows a builder reporting a tempting extra check instead of adding it |
| 16 | Records: one-line decision log, Timeline length check, plain-language catch-ups | Timeline lines of at most 160 characters, a vault-check length warning, a plain-language catch-up rule | Vault-check tests warn on long lines and oversized records; the root file is no larger |
| 17 | Adapters: capability table with declared fallbacks, enforced by check-core and a two-setup conformance run | Each adapter declares native, fallback or n/a per capability; check-core rejects tool names in core outside an allowlist | check-core fails on a missing table or row; fixture scenarios pass on two setups |
| 18 | Wait for events instead of polling: core rule, polling budget and declared watch mode | Wait on the setup's notify capability; polling is a budgeted fallback; delivery watches declare a mode (drive, threads-only, check) | Two-worker fixture shows one wait per worker and at most two session reads before each report, 3 of 3 runs on two setups; reads and status calls drop at least 50% against a baseline |
| 19 | Core steps: resume orientation and an unanswered-message check, with optional native hooks per harness | A resume orientation after start, resume or compaction, and an unanswered-message check before a turn ends; hooks may automate them | A mid-turn message is answered or named in 3 of 3 runs on two setups; the first reply after forced compaction lists items needing the user; a stop hook allows the stop on its second call |
| 20 | Tool-call metrics from session logs, then fold the top repeats into one status command | A per-harness reader counts calls and repeats; the most repeated read-only calls become one status command | The reader works on two harnesses' logs; a baseline day is recorded; calls per verified result drop with quality unchanged |
| 21 | Effort budgets per workflow | Each workflow states its scale (workers, tool calls per step, rounds) and what to do at the limit; budgets go in briefs | Small, medium and large replays stay within budget or log why, 3 of 3 runs on two setups |
| 22 | Coordinator reads pointers, not whole worker reports | Reports keep a fixed head (status, result, evidence pointers); the coordinator opens the body only to verify; records keep pointers | Bytes read per collected report drop at least 50% with no missed findings, on two setups |
| 23 | Stricter evals: pre-registered bar, unchanged-copy control, leave-one-out over rules, A/B order swap | Fix the bar first, run against an unchanged copy, add a negative control, leave each rule out in turn, swap A/B order for model judges | The evaluator refuses to report a promotion without a threshold recorded first; a leave-one-out run over PR #12's rules is recorded |
| 24 | Compaction and restart probe check: four questions, artifacts scored | After forced compaction ask about recall, artifacts, continuation and decisions, each scored 0–3 | Baseline recorded; the artifacts probe averages at least 2 on two setups |
| 25 | Make recording steps safe to rerun (idempotent) | State-changing steps derive what to do from current state, write via temp file and rename, and state rerun behaviour | Interrupting launch recording and finish at each write point then rerunning leaves no duplicates or orphaned claims on two setups; a same-event-twice test for log-event |
| 26 | Worker status words: add done_with_concerns and needs_context | Statuses done, done_with_concerns, needs_context, blocked, question, with defined coordinator handling | With an ambiguous brief the worker reports needs_context instead of adding a gate in at least 2 of 3 runs on two setups |
| 27 | Keep always-loaded files stable for prompt caching | Stable content only in always-loaded files; volatile content read on demand; batched edits; a hygiene audit | Hygiene flags volatile content on a seeded fixture; cached-input share reported before and after where logged |

Order proposed for context growth: #18 first, then #22, then #20's measurement part (a baseline before and after),
then #17. Later: #13, #16, #19, #21, #24 and #27. Size caps and character limits in #14 and #16 were placeholders to
tune, not measurements.

### Dependencies the issues named
- #17 is a prerequisite for most of its siblings; #14 is the mechanism #17 extends, and #13, #15 and #16 refer to
  #14's enforcement.
- #13 and #21 overlap (one loop against budgets by task size); #16 and #22 overlap (what is written against what is
  read).
- #15 and #26 complement each other; #23 supports #14; #27 relates to #14; #19, #24 and #25 are siblings.

### Sources the issues cite
| # | Sources |
|-|-|
| 13–16 | https://github.com/cursor/plugins/tree/main/pstack |
| 17 | https://cognition.com/blog/multi-agents-working |
| 18 | https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/autonomous-run.md, https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/babysit.md, https://github.com/cursor/plugins/blob/main/pstack/automations/benny/FOR_AGENTS.md |
| 19 | https://learn.chatgpt.com/docs/hooks, https://github.com/openai/codex/issues/37937, https://code.claude.com/docs/en/hooks, https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents |
| 20 | https://www.anthropic.com/engineering/writing-tools-for-agents, https://github.com/cursor/plugins/blob/main/pstack/skills/principle-build-the-lever/SKILL.md, https://github.com/cursor/plugins/blob/main/pstack/skills/principle-explain-the-number/SKILL.md |
| 21 | https://www.anthropic.com/engineering/multi-agent-research-system |
| 22 | https://www.anthropic.com/engineering/multi-agent-research-system, https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents, https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus |
| 23 | https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/eval.md, https://github.com/cursor/plugins/blob/main/pstack/skills/benchmark-checklist/SKILL.md, https://www.anthropic.com/engineering/multi-agent-research-system |
| 24 | https://factory.com/articles/coding-agent-context-compaction, https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents |
| 25 | https://github.com/cursor/plugins/blob/main/pstack/skills/principle-make-operations-idempotent/SKILL.md, https://github.com/cursor/plugins/blob/main/pstack/skills/principle-separate-before-serializing-shared-state/SKILL.md, https://www.anthropic.com/engineering/multi-agent-research-system |
| 26 | https://github.com/obra/superpowers/blob/main/skills/subagent-driven-development/SKILL.md |
| 27 | https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus |

### Notes behind individual proposals
- **#18:** the event-wait commands were already documented in an adapter, so heavy polling was a habit, not a missing
  tool. Effort M.
- **#19:** a session-start hook for the compact and resume cases injects a short orientation; a stop hook blocks the
  end of a turn once if a message arrived and the reply does not mention it. It must honour the harness's
  stop-hook-active flag, because a hook without a cap on repeated blocks can loop forever. One harness's hooks page
  showed no equivalent flag. Fits the rule that hooks follow an incident and are the user's decision. Effort M.
- **#20:** Anthropic advises tracking total tool calls and treating many redundant calls as a sign tools should merge.
  Effort S–M.
- **#21:** agents judge effort poorly; explicit scale tables fixed it (for example, simple fact-finding as one agent
  with 3–10 calls). Effort S.
- **#22:** anything dropped from context should be recoverable from its path (restorable compression). Effort S.
- **#23:** add an unrelated task to catch rules that fire where they should not; swap A/B order to catch a judge that
  favours the longer answer. Effort M.
- **#24:** in the cited vendor study, tracking artifacts was the weakest area for every compaction method. Effort M.
- **#25:** half-written leftovers must be recognisably stale. A past "recover missed child handoffs" fix showed the
  problem was real. Effort M.
- **#27:** cached input was reported at about a tenth of the uncached price. Effort S.
- **Rule-to-enforcer table** (a sharpening of #14, not filed as its own issue): one table pairs each rule with its
  enforcer or marks it a judgment call; fix at the highest level that works (structure, then a check, then a test,
  then prose); every new check ships with a test that fails on a reverted copy of a real past miss; allowed exceptions
  carry a reason, an expiry and the user's approval; a repeated correction moves its rule up a level. Effort S.

### Considered and rejected
- "Never block on the human" and rules against parking reversible work: conflict with the grant model.
- "A plateau means pivot, not stop": contradicts the #13 stop rule.
- Fanning out across chat transcripts to recall history: expensive, and it reads other projects' history.
- Default swarm, arena and interrogate panels: rejected with the autonomy defaults.
- Task-board and watchdog systems that need a database or daemons: break the Markdown-only design; the open-tasks
  script already acts as a ready queue.
- Token-level tool masking and deliberate formatting variation: not possible on hosted harnesses, or low value.
- A JSON feature list that models overwrite less readily: conflicts with Markdown records, which already carry YAML
  frontmatter.
- Handoff instead of compaction: the tool that pioneered it reportedly brought compaction back (search summary).
- A separate execution-plan file: largely what task records plus checkpoint restart already do
  (https://developers.openai.com/blog/run-long-horizon-tasks-with-codex.md).
- Code execution through MCP: Laima drives tools through the CLI, so little MCP traffic to save.
- Single-threaded writes, clean-context review and a stronger model to consult: confirmed what Laima already did.

## Lessons from reviewing PR #12

PR #12, "Workflows: check scope and surface the next delivery decision", changed seven files (+35/−7): the investigate
and build workflows, `finish`, `wrap-up`, their cases and `docs/testing.md`. Its motivation was three incidents: an
unasked publication decision, a minor fix that distracted from the rest of a diff, and repeated searches that could
not answer the question. A read-only review while it was open judged it **not enough**: a sensible narrow patch that
left size, enforcement, catch-up wording and metrics untouched. It was merged the same day.

| Observed problem | Covered? | Notes |
|-|-|-|
| Investigations loop with no exit test or round limit | Partly | Added an up-front decision, distinguishing check and reversing result, and a stop rule ("continue only for a named check whose result could change the decision"), but no limit on rounds |
| Workers layer gates beyond the brief | Partly | A full-diff check against the ask catches drift afterwards; nothing says the kickoff bar is the whole bar |
| Records too long | Not | No decision-log format or tool-call bound |
| Startup files too big, rules repeated in prose | Not | Root file and check scripts unchanged; only prose and manual test tables added |
| Catch-ups too technical | Not | |
| Missed delivery decisions after reviews | Covered | `finish` states the verified stage and next actor and asks before pushing under a local-only limit; `wrap-up` checks the delivery stage before a PR exists and separates pending delivery from Waiting on you |
| Savings claims unmeasured | Barely | One caution that token counts are not billed credits |

Lessons drawn:
- **A stop rule without a bound is the loop reworded.** "Try an alternative until the options are exhausted" lets a
  model keep finding one more option. Bound repeats on one assumption (→ #13).
- **Prose rules without enforcers accumulate.** All five new rules were prose with manual scenarios under "Not yet
  run". Prefer a check, and delete prose the check covers (→ #14). A first review claimed size guards were missing;
  in fact the root file had warn and error limits far above its size, while workflow and role files had none, so
  growth went unchecked.
- **"Startup size unchanged" can hide growth elsewhere.** The claim covered only the root file; a workflow file grew
  by about a third.
- **Catching drift after the fact is weaker than setting the bar up front** (→ #15), and a mandatory extra full-diff
  read adds cost to an already read-heavy process.
- **Validation should replay the real miss.** The PR's evidence was two matched nine-scenario before/after runs of
  fresh "what would you do" prompts (baseline 8/9, candidate 9/9, both 9/9 on repeat; input usage changed direction on
  repeat, so no savings shown). The original incidents had no controlled reproduction; the suggested replay of a real
  looping investigation was not done (→ #23).
- **Reconcile wording before relying on a quoted line.** The review saw a later reword of "safety hazards introduced
  by the change block delivery" to "preserve grants", but the merged diff still showed the first wording.
- **A permission error is not something to work around.** Filing the follow-up issues first failed on missing
  integration access; no other route was tried until access was granted.
