# Orchestration research

Historical, 2026-12-15. A survey of how other agent tools organise sessions, compared with three topologies sketched
for Laima. Recommendations here were proposals at the time; what was adopted is listed at the end. Sources were read
on that date unless marked as seen only in a search summary.

## Three early topologies and a hybrid

The drawings are in [the design history](../history/README.md).

| Topology | Shape | Reading at the time |
|-|-|-|
| Leads as mini-orchestrators | A lead per task decides "quick or workflow"; Laima hears only from leads | A nested orchestrator: every instruction and report is translated twice, and a quick task still pays for a lead. One harness forbids nested teams, a hint that nesting is hard to keep reliable |
| Self-sufficient sessions | Laima triages quick, medium or hard, starts sessions and periodically reads records and reports | A task board with no events: nothing wakes Laima when a report lands, so handoffs are easy to miss; cheap on context |
| Flat | Every session reports straight to Laima | A pure supervisor: every report lands in the coordinator's context, which grows until it fails |

The proposed hybrid: triage every task into quick, medium or hard; Leads only for hard tasks; every session writes a
report file in the task folder and wakes Laima with one line that points at it; workers report to their Lead;
decisions that need the user go straight to Laima as `needs_user`, not through the Lead. A "wake" is whatever the
adapter offers: a multiplexer wait or event, a file watcher, or a timed check as the last resort.

## Nine patterns from other tools

### 1. Orchestrator and workers, short summaries returned
A lead hands bounded subtasks to workers in their own context windows; only a summary comes back.
- Sources: Anthropic's research system, where subagents write output to files and pass references
  (https://www.anthropic.com/engineering/multi-agent-research-system); Claude Code subagents
  (https://code.claude.com/docs/en/sub-agents); OpenAI agents-as-tools
  (https://openai.github.io/openai-agents-python/multi_agent/); Amp's Task subagent
  (https://ampcode.com/docs/models-and-subagents); omp's `task` tool (search summary only); Cognition's manager and
  child agents (https://cognition.com/blog/multi-agents-working).
- Strengths: the lead's context stays small; helpers run in parallel.
- Failure modes: a supervisor lost quality and spent more tokens by translating between workers and user
  (https://www.langchain.com/blog/benchmarking-multi-agent-architectures); about 15× the tokens of a chat (Anthropic);
  managers over-prescribe, assume children share their state, and children do not report to each other unless built to
  (Cognition).

### 2. Handoff or swarm
A triage agent hands the conversation to a specialist that answers directly until it hands off again (OpenAI handoffs,
LangGraph swarm; same two pages as above). Slightly beat the supervisor on quality with fewer tokens, because nothing
is translated. Control does not return unless a return handoff is registered, one agent is active at a time, and
nobody keeps an overview.

### 3. One writer, read-only helpers
Only one agent edits; others add judgment without writing, such as a clean-context reviewer or a stronger model to
consult. Cognition: "writes stay single-threaded", and its reviewer found about 2 bugs per PR, roughly 58% severe
(https://cognition.com/blog/multi-agents-working); "actions carry implicit decisions"
(https://cognition.ai/blog/dont-build-multi-agents); Amp's read-only Oracle (https://ampcode.com/news/oracle).
No conflicting edits and clean context finds real bugs; but the coder must filter findings or loops and out-of-scope
work follow, and a weaker model does not know when to ask.

### 4. Contract first, fresh workers, independent validators, state in files
The orchestrator writes testable assertions before planning, hands each unit to a fresh worker, and the system inserts
fresh validators at milestones that report gaps without fixing them. Sources: Factory Missions, "agents are highly
reactive to their context" and implementers judge their own work worse (https://factory.com/news/missions-architecture,
now https://docs.factory.com/workstreams/overview); superpowers' fresh implementer per task with per-task and
whole-branch review and a ledger
(https://github.com/obra/superpowers/blob/main/skills/subagent-driven-development/SKILL.md); Anthropic's long-running
harness with an initializer, a progress file and a feature list
(https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents). Small focused contexts, restarts
from files, unbiased validators; more sessions and everything rests on the contract's quality.

### 5. Shared task board with claims
Agents claim tasks from a shared list; dependent tasks unlock when others close. Claude Code agent teams (experimental:
https://code.claude.com/docs/en/agent-teams), beads (search summary), Gas City reading progress "from the bead store
and event bus rather than being called back directly" (https://docs.gascity.com/getting-started/how-gas-city-works).
State survives crashes; but status "can lag", there is no restore after resume, no nested teams and "significantly
more tokens"; practitioners called beads "a good idea with a bad implementation"
(https://news.ycombinator.com/item?id=46458936).

### 6. Event-driven inbox and a reconcile loop
Messages arrive between tool calls or start a turn when idle; a loop compares what should run with what does and
nudges anything stuck. Claude Code cross-session messaging, which can refuse bursts when an inbox is full
(https://code.claude.com/docs/en/cross-session-messaging); Gas City's event stream plus reconciliation; Gas Town's
watchdogs (https://github.com/steveyegge/gastown/blob/main/docs/glossary.md). Prompt handoffs without polling; a dropped
wake is a missed handoff unless something reconciles, and watchdog layers add complexity.

### 7. Parallel isolated worktrees, human as merger
One branch per task, no coordination, a human reviews and merges: Conductor (https://www.conductor.build/docs), Claude
Squad (https://github.com/smtg-ai/claude-squad), GitHub Copilot coding agent, Google Jules (all four from search
summaries). Simple and robust (https://news.ycombinator.com/item?id=46902368); review becomes the bottleneck and merge
conflicts land on the human.

### 8. Best-of-N or arena with a judge
The same task runs N times and a judge or human picks or grafts: Cursor best-of-N (search summary), Codex cloud
attempts (third-party source only), Jules parallel runs, pstack arena and swarm
(https://github.com/cursor/plugins/blob/main/pstack/skills/arena/SKILL.md, and `skills/swarm/SKILL.md` beside it).
Quality on design-shaped tasks at N times the cost, with judge bias.

### 9. Workflow run by code
A script runs the steps and calls the model only for judgment. OpenAI: code-run flows are "more deterministic and
predictable, in terms of speed, cost and performance" (https://openai.github.io/openai-agents-python/multi_agent/);
Gas City formulas compile to a task graph. Cheapest and most reliable handoffs; less flexible and real engineering.

### How the topologies mapped
- Leads as mini-orchestrators: pattern 1 nested twice, with double translation, a lead even for quick work, and the
  shared-state assumption.
- Self-sufficient sessions: pattern 5 without pattern 6; reading files only on a timer is the setup most likely to
  miss handoffs.
- Flat: pattern 1's pure supervisor; it holds only if results come back as short summaries plus file references.
- The hybrid: pattern 1 with Leads only when needed, plus pattern 6 wakes and files instead of messages. Sending
  decisions straight to the coordinator matches "asks you when a decision is yours" (Factory).

What the sources added that no topology had: one writer per repository or worktree; validators the system inserts
rather than a lead's self-check; a ready queue with claims; a reconciler so a dropped wake is caught; best-of-N for
design tasks; workflows run from a script.

## Three core designs

| Design | How | Context and cost | Handoffs and restarts | Adapters need |
|-|-|-|-|-|
| A. Ledger and reconciler | Records stay the source of truth; each session writes its report and appends one line (status, `needs_user`, pointer) to an append-only per-task events file; a cheap reconciler (script, or the coordinator's first step each turn) compares records with live sessions; the coordinator wakes only on changes | Lowest | A lost wake is caught on the next reconcile; best restarts | List sessions and liveness, wake the coordinator or fall back to a timed check, write files |
| B. Contract and validators, no long-lived leads | For hard tasks the coordinator writes Done-when assertions first; each unit goes to a fresh short-lived worker; a fresh validator runs at each milestone; the coordinator holds only the contract and a ledger | Small; more but shorter sessions | Fixed handoff points; resume from the ledger. Removes leads whose own context fills | Launch with a brief, capture reports, liveness |
| C. Script runs the workflow | A run script executes each workflow as a small state machine (launch, wait through the adapter, check the done predicate) and calls the model only for triage, judgment and the user's decisions | Fewest orchestration tokens | Most reliable | A full adapter capability table; strains the Markdown-only design |

**Recommendation at the time:** design A as the foundation with the hybrid's triage on top: wakes only point at the
record, so a lost one costs time, not the handoff; Leads only for hard tasks, with workers filing reports in the task
folder; `needs_user` decisions reach the coordinator directly; one writer per worktree; validators always fresh
sessions. Hold design C until evaluations show model-run orchestration missing things.

**Deciding test (proposed, not run):** the hybrid on design A against design B. Fixture: one hard task with three
units, a decision for the user partway through, one worker crash, one forced compaction of the coordinator and an
unrelated incoming message. Each design three times on two different harness and multiplexer setups. Metrics:
coordinator peak context and total tokens, tool calls, time from `needs_user` to the user being told, missed handoffs,
a compaction probe score, correctness against the contract and conflicting writes. Thresholds written down before the
first run.

## Gaps the research named
- Search summaries only: Copilot coding agent, Jules, Conductor, Claude Squad, beads, omp, Cursor best-of-N, Amp
  handoff. Third-party only: Codex cloud attempts. Not covered: X, and Devin's and OpenHands' own pages.
- Practitioner threads sampled were mostly sceptical about cost and code quality. Gas Town was reported retired in
  favour of Gas City (search summary). Jules's status was unverified.
- Further pages found later but not opened: https://www.anthropic.com/research/multi-agent-research-system,
  https://github.com/anthropics/anthropic-cookbook/blob/main/patterns/agents/prompts/research_lead_agent.md,
  https://code.claude.com/docs/en/agents, https://docs.factory.com/missions/overview,
  https://github.com/langchain-ai/langgraph-supervisor, https://openai.github.io/openai-agents-python/handoffs/,
  https://developers.openai.com/api/docs/guides/agents/orchestration, https://yegge.ai/essays/welcome-to-gas-city/,
  https://github.com/steveyegge/beads/blob/main/README.md, https://jules.google/docs/,
  https://forum.cursor.com/t/cursor-3-worktrees-best-of-n/156507.

## What carried forward
- Adopted: Leads only for integration, fan-out or co-design; reports on disk with a short numbered head that points
  at them; decisions always reach Primary; one writer per folder; review always in a fresh separate session; Primary
  verifies rather than trusting a report.
- Not adopted: an append-only events ledger with a reconciler script, design B's lead-free contract runs, and
  design C's run script. Orientation and `launch` step 7's report collection play the reconciler's part.
