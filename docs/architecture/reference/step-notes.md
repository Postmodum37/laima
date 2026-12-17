# Step notes from the early task flows

Historical, written before 2026-12-15. Each box in the early task-flow drawing stood for one of these notes. They
read as instructions because that is how they were drafted; they are kept as design input, not as rules. The current
jobs are in [`actions/`](../../../actions/AGENTS.md) and their sequencing in
[`workflows/`](../../../workflows/AGENTS.md).

"Mid-tier" and "high-tier" are the notes' own words for model strength; effort is the reasoning-effort setting.

## Flows the notes belonged to

| Flow | Path |
|-|-|
| Basic | Plan → *Plan highly complex or uncertainty high?* (No → Build → Review → Ship → Verify → Report; Yes → Report) |
| Investigation | Investigate → *Issue actionable?* (No → Report; Yes → *Issue complex?*: No → Build; Yes → Plan → *Plan highly complex?* (No → Build, Yes → Report); Really complex → Report). Build → Review → Ship → Verify → Report |
| Quick | *Urgency?* (High → Triage; Low → Plan) → *Confidence?* (High → Build; Low → Review → Build) → Ship → Verify → Report |
| Research | Research → Verify → Report |
| Explore | Explore → Consolidate → Verify → Report |

## Steps

### Triage
Decide what to do first about an urgent problem. Confirm who or what is affected, how serious the impact is, and
whether it is spreading. Gather enough evidence to choose an immediate response; a proven workaround can be right
while the cause is still open. Pass the proposed response to Confidence with its evidence, what it should achieve and
any uncertainty that could make it the wrong move.
Effort: mid-tier at medium when symptoms fit a known response; high-tier at medium when several systems or groups are
affected; high effort when conflicting evidence could change the immediate action.

### Investigate
Establish what was expected, what happened, who or what was affected and under which conditions. Gather examples,
relevant records, recent changes and similar cases where the outcome was correct. Find a way to confirm the problem
and run it: reproduce the symptom, inspect an affected case, or compare affected and unaffected cases. Once confirmed,
trace where the outcome first diverges and test the strongest competing explanation. Hand off what the evidence
establishes about the problem, its scope and its cause; a symptom can be confirmed while its cause stays uncertain.
Include inspectable evidence and, where a consequential question remains, the next check that would answer it.
Effort: mid-tier at medium with an affected case and a direct check; high effort when the check must distinguish
plausible causes; high-tier at high when the symptom spans systems or evidence conflicts.

### Explore
Survey a topic when the useful questions or options are still unclear. A lead picks areas and gives each worker a
bounded gathering task; workers return concrete observations and examples with sources, including gaps and conflicts.
The lead decides which observations warrant follow-up and passes the promising directions, their evidence and the
open questions to Consolidate.
Effort: mid-tier lead at medium; low-tier workers at low.

### Research
Answer a defined question. The lead identifies what evidence would answer it and gives workers focused gathering
tasks; workers return sourced observations, including evidence that challenges the likely answer. The lead decides
what the evidence establishes and passes the answer to Verify with a source for each material claim, naming any
disagreement that affects it and any part still open.
Effort: mid-tier lead at medium; low-tier workers at low.

### Consolidate
Bring Explore's observations together: group related ones, merge duplicates and keep each finding linked to its
evidence. State which directions look promising and why, where observations disagree and which questions remain open.
Effort: mid-tier at medium when observations fit; high effort when a contradiction could change a finding; high-tier
at high when the conclusion depends on several interacting findings.

### Plan
Produce a verified plan file that shows how to solve the issue and how to confirm the fix; the saved file is what
Build works from. The planner:
- defines the problem concretely: what happens today, what should happen, which constraints must hold;
- chooses the smallest change that fully solves it, and for each consequential change explains why it is needed,
  confirms it is workable and accounts for effects on callers and existing behaviour;
- separates fixed requirements from implementation choices, resolves choices it can from evidence, and gives the user
  a recommendation for choices that need the user's judgment;
- writes implementation steps and acceptance checks, detailed enough to act on while leaving routine details flexible.

Before handoff it walks a concrete failing case through the proposed changes to the expected result, confirms each
required outcome has a check and that at least one check would catch a plausible incomplete fix. A complex plan gets a
fresh reviewer to challenge assumptions and tradeoffs; the planner owns the final file and revises it for confirmed
findings. The plan is ready when Build can proceed with consequential decisions settled.
Effort: mid-tier at high when the change is bounded and an established approach fits; high-tier at high when
decisions interact, approaches trade off, or a wrong assumption would cause substantial rework.

### Build
Implement the verified plan or the response Triage proposed; when investigation routes a straightforward issue
directly to Build, implement the fix it describes. Reopen a plan decision only on concrete evidence that it will not
work as planned. Run the relevant checks, then pass the change and results to Review (or to Ship in the quick flow).
Effort: mid-tier at medium; high-tier at medium for demanding work; high effort for a specific difficulty.

### Review
Check whether the work stayed within the agreed plan, scope and task rules. A build is judged on its implementation,
another action on its outcome, a whole task on both process and delivery. Use the plan where one exists and the
stated requirements always; for each departure say what was expected, what happened and whether it needs correction.
A builder may choose a simpler implementation where the plan leaves that open.
Effort: mid-tier at medium; high-tier at medium when several decisions must be weighed together; high effort for a
specific adherence question.

### Ship
Make the completed result available to its intended recipient: for code, release to production and enable it for the
intended audience; for a document, deliver it where the recipient can reach it. Ship is complete when the recipient
has access; record what was delivered, where, and what confirms it. Verify then checks it works as intended.
Effort: mid-tier at medium for an established procedure; high-tier at medium when delivery coordinates several
systems; high effort only for a specific delivery decision.

### Verify
Check the final result against the task's original goal with a check that would reveal an incomplete or incorrect
outcome. For a shipped fix, try the scenario that prompted it in production and record what the user now sees; for
research or exploration, trace the conclusion back to its sources. Record what was expected, what was observed and
where or how to check it, and whether the goal was met; name any failure or unverified part.
Effort: mid-tier at medium for a direct check; high-tier at medium when several results must be interpreted together;
high effort when evidence is indirect or conflicting.

### Report
The session that did the work reports the outcome: to the user directly for a task the user started, otherwise back
to the originating Laima session, which uses it in its reply. Lead with the result and the evidence needed to trust
it; say so when nothing was actionable or planning stopped on an unknown, and when action is needed, who does what
next. Report uses the existing session and needs no model setting of its own.

## Decision points

Each decision was made by the session already working, at its current tier and effort, and recorded in one sentence
naming the route and the reason.

| Decision | Question | Routes |
|-|-|-|
| Urgency | Would waiting to plan allow meaningful harm to occur or continue? An outage, ongoing data loss or a deadline with a concrete consequence can make a simple task urgent. | High → Triage (say who is affected and why waiting matters). Low → Plan. |
| Confidence | Is there enough evidence to build the response from Triage or Plan? | High → Build. Low → Review the approach first, naming the assumption or risk, then Build. |
| Issue actionable | Does the investigation establish a concrete problem and a useful next action? A confirmed problem can be actionable while its root cause is open, for example when a workaround lets users finish their task. | Yes → Issue complex (state problem, evidence, next action). No → Report what was established and why nothing is actionable now, and what would reopen it. |
| Issue complex | What still needs deciding before the issue can be addressed? | No → Build (the fix and its check can be named). Yes → Plan (name the design choice to resolve). Really complex → Report: a scope or ownership decision is needed first; state it, who can make it, and a recommendation. A hard issue with a clear goal and owner still goes to Plan. |
| Plan highly complex or uncertainty high | After plan verification, would Build still have to guess about something that could change the solution? | Yes → Report the unresolved decision, its effect and what would settle it, with a recommendation where the user decides. No → Build from the saved plan. |

## What carried forward

- The nine actions descend from these steps; Explore and Consolidate merged into `explore`, Report became the numbered
  handoff every session writes.
- The decision points became judgment inside actions and workflows: investigate stops at a recommendation, a plan
  needs the user's approval, and urgency selects the incident workflow.
- Review became mandatory and separate for every change instead of a branch taken on low confidence.
- The per-step effort guidance moved to routing in setup; see [model-tiers-research.md](model-tiers-research.md) for
  how it compared with later research.
