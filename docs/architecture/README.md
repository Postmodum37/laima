# Architecture

How Laima's parts fit together and why, drawn so you can see a task's path without reading every rule. Each
diagram links to the file that owns the rule; when a diagram and its owner disagree, the owner wins and the diagram
gets fixed. Diagrams are Mermaid, which GitHub renders in place; edit the text block to change one.

This page is for people. No session loads it, so a rule belongs in its owner file, not here.

## Status

Each element carries one of two labels. Check the owner file before relying on a label: they record when this
page was last aligned, not a live check.

| Label | Meaning |
|-|-|
| **Implemented** | In the core files. |
| **Target** | Agreed direction; no core file carries it yet. |

| Element | Status | Owner |
|-|-|-|
| Quick vs Task intake | Implemented | [`AGENTS.md`](../../AGENTS.md) § Intake |
| Delegation preview before launching sessions (on request or user rule) | Implemented | [`preview`](../../.agents/skills/preview/SKILL.md) |
| Pre-launch route check for Laima launches (Codex `PreToolUse` hook; script shipped, installation separate) | Implemented | [`launch`](../../.agents/skills/launch/SKILL.md) step 4, [`check-launch-route`](../../.agents/skills/launch/scripts/check-launch-route) |
| Nine actions | Implemented | [`actions/`](../../actions/AGENTS.md) |
| Five roles (`lead`, `worker`, `fast-worker`, `reviewer`, `advisor`) | Implemented | [`roles/`](../../roles/AGENTS.md) |
| Judgment guides (briefing, delegation, verification, handoffs) | Implemented | [`guides/`](../../guides/AGENTS.md) |
| Separate-session review, always | Implemented | [`guides/delegation.md`](../../guides/delegation.md) |
| Numbered reports (`message-<slug>-r<n>.md`) and report sections | Implemented | [`launch`](../../.agents/skills/launch/SKILL.md) § The report block |
| Checkpoint restart near 80 turns or 250k tokens | Implemented | [`guides/context-handoffs.md`](../../guides/context-handoffs.md) |
| Seven workflows orchestrating actions and roles | Implemented | [`workflows/`](../../workflows/AGENTS.md) |
| `workflow:` in task records; user workflows in setup | Implemented | [`local/work/AGENTS.md`](../../local/work/AGENTS.md), [`templates/setup.md`](../../templates/setup.md) § Own workflows |
| Primary rollover through a typed recipient route | Implemented | [`launch/reference.md`](../../.agents/skills/launch/reference.md#primary-rollover), [`primary-address`](../../.agents/skills/launch/scripts/primary-address) |
| One task folder in the vault (`local/work/<id>/<id>.md` beside its plan, briefs, reports and messages), archived whole | Implemented | [`local/work/AGENTS.md`](../../local/work/AGENTS.md#the-task-folder), [`wrap-up`](../../.agents/skills/wrap-up/SKILL.md) step 4 |

## Three layers

A **role** is what kind of session it is, an **action** is what kind of job it does, and a **workflow** orchestrates
sessions and actions into a sequence. Guides hold judgment several of them share; skills hold mechanical procedures;
adapters hold what one harness or multiplexer does.

```mermaid
flowchart LR
    W["workflows/<br/>sequence, staffing, handoffs,<br/>approval and stop, done"]
    A["actions/<br/>how a job is done,<br/>evidence it owes"]
    R["roles/<br/>session identity,<br/>authority, handback"]
    G["guides/<br/>briefing, delegation,<br/>verification, handoffs"]
    S[".agents/skills/<br/>preview, launch, finish, wrap-up ..."]
    AD["adapters/<br/>harness and multiplexer<br/>mechanics"]
    L["local/Laima/<br/>user workflows add under new names;<br/>guides, actions and roles add or layer;<br/>my-* skills add"]
    W -->|orders and staffs| A
    W -->|assigns| R
    A -. judgment .-> G
    R -. judgment .-> G
    W -->|sessions started by| S
    S -->|per tool| AD
    W -. judgment .-> G
    L -.-> W & A & R & G & S
```

| Decision | Why | Owner |
|-|-|-|
| A workflow owns sequence, where a session continues, changes or runs in parallel, handoff recipients, approval and stop points, and completion | One place to read a task's whole shape; actions stay reusable across workflows | [`workflows/AGENTS.md`](../../workflows/AGENTS.md) |
| An action owns its job instructions and evidence, not staffing | The same job (verify, review) appears in several workflows | [`actions/AGENTS.md`](../../actions/AGENTS.md) |
| A role owns identity and authority, not job steps | A worker may carry several actions; duplicating steps in roles drifts | [`roles/AGENTS.md`](../../roles/AGENTS.md) |
| No one-session-per-action rule | Coupled steps keep context in one session; staffing follows the delegation guide | [`guides/delegation.md`](../../guides/delegation.md) |
| User workflows stay distinct from actions and are registered in setup | Personal orchestration survives core updates without being rewritten as actions | [`docs/authoring.md`](../authoring.md) § Core or local |

## Intake and topology

Primary is the single desk: intake, the record, approvals and verified delivery. It picks a workflow first, runs
the conditional delegation preview check before starting any session when the user or `local/Laima/user.md`
§ Their rules asks for one, and then launches the owned step: itself, one direct worker, or a Lead.

```mermaid
flowchart TD
    U([Request]) --> P{Primary: Intake}
    P -->|missing choice changes goal,<br/>scope or permission| Q[/"Rough: one focused question, stop"/]
    Q -. answer arrives .-> P
    P -->|short read-only lookup| QK["Quick: Primary answers<br/>no record, no session"]
    P -->|anything else| T[Task: record opened,<br/>workflow chosen]
    QK -. grows past a few minutes,<br/>needs edits or review .-> T
    T --> H{Active harm?}
    H -->|yes| INC["incident workflow:<br/>impact and relief first<br/>(skips preview)"]
    H -->|no| WF{Workflow by Use when}
    WF -->|answer from what Primary<br/>can read, worth a record| ANS[answer workflow:<br/>Primary, no session]
    WF -->|delegated workflow| PV{"Delegation preview?<br/>user asked or user.md rule<br/>(skip if user skipped/staffed<br/>or already approved)"}
    PV -->|"yes: prepare dispatch,<br/>start nothing"| PVA[/"Show plan, record verbatim + needs_user.<br/>Approve · Adjust · Solo* · Cancel<br/>(*only when Lead or parallel; review stays)"/]
    PVA -->|adjust needs confirmation| PVA
    PVA -->|cancel| CAN(["Stop: drop or park task"])
    PVA -->|"approve, adjust+go,<br/>or solo"| ST{"Staff and launch owned step"}
    PV -->|"no / skipped:<br/>note reason in receipt"| ST
    INC --> ST
    ANS --> F
    ST -. material change before start<br/>or in Lead children .-> PVA
    ST -->|single track or Solo| DW[Direct worker or fast-worker<br/>reports to Primary]
    ST -->|integration, fan-out<br/>or co-design| LD[Lead<br/>children report to the Lead]
    ST -->|review| RV[Fresh separate reviewer]
    DW --> V[Primary verifies decisive evidence]
    LD --> V
    RV --> V
    V --> F[finish: deliver, release, close]
```

| Decision | Why | Owner |
|-|-|-|
| Quick lookups leave no record; anything with a decision worth keeping becomes a task | Records stay meaningful and the log free of noise | [`AGENTS.md`](../../AGENTS.md) § Intake |
| Primary delegates execution, including code edits | The desk stays available while visible sessions work | [`AGENTS.md`](../../AGENTS.md) § Intake |
| Delegation preview is conditional in core (on user request or a `local/Laima/user.md` § Their rules rule) and sits before any session starts; Rough asks its clarifying question first, while Quick, `answer`, `incident`, user skips/named staffing and already-approved dispatches skip it | Keeps short delegated requests transparent without adding latency where the user did not ask for a preview or delay causes harm | [`preview`](../../.agents/skills/preview/SKILL.md), [`launch`](../../.agents/skills/launch/SKILL.md) step 1 |
| Preview offers Approve, Adjust (apply and go, or re-ask with the full revised preview; task-only unless promoted), Solo only when proposing a Lead or parallel sessions (separate review stays) and Cancel; approval starts only the shown owned step within existing grants, and any material change before start or in a Lead's children stops to re-preview | What the user saw is what starts once, outward steps keep their own grants, and silent plan drift is caught before launch | [`preview`](../../.agents/skills/preview/SKILL.md) steps 2–5 |
| A Laima launch needs its single `Route` block recorded and matching the literal argv before dispatch; the installed Codex hook denies a missing block, a model/effort mismatch or an inaccurate cited row | Trial launches omitted the comparison and landed on an effort other than the one weighed; a pre-dispatch deny is cheaper than catching the wrong route after spend | [`launch`](../../.agents/skills/launch/SKILL.md) step 4, [`preview`](../../.agents/skills/preview/SKILL.md) step 2, [`check-launch-route`](../../.agents/skills/launch/scripts/check-launch-route) |
| A Lead only for integration, fan-out or co-design | A Lead absorbs child noise but costs a session; single-track work needs none | [`guides/delegation.md`](../../guides/delegation.md) |
| Decisions, blockers and verified outcomes always reach Primary | A Lead filters chatter, never visibility | [`roles/lead.md`](../../roles/lead.md) |

## Workflows

Seven workflows, chosen by "Use when" in [`workflows/AGENTS.md`](../../workflows/AGENTS.md). Status: Implemented.
Each step names its action; a step's route comes from setup's step row, else its role row. Where that row holds
a pool, [`launch`](../../.agents/skills/launch/SKILL.md#which-harness-model-and-effort) chooses per task by the
[routing guide](../model-routing.md#choosing-among-eligible-routes) and its dated comparison.

### Build and planned build

A planned build adds a read-only plan and a hard stop for the user's approval; the build then starts fresh from the
approved plan, not from the planner's transcript.

```mermaid
flowchart TD
    subgraph PB [planned-build only]
        PL["plan: worker or Lead, read-only"] --> PR{Risky or configured?}
        PR -->|yes| PRV[Separate reviewer checks pinned plan]
        PR -->|no| AP
        PRV --> AP
        AP[/"Primary checks plan, asks with recommendation.<br/>STOP until the user approves"/]
    end
    AP -->|approved: fresh session| B
    START([Clear change]) --> B["build: worker, or Lead for<br/>integration or parallel pieces"]
    B --> R["review: fresh separate reviewer<br/>on the pinned head"]
    R -->|findings to the launching session,<br/>which verifies them| FX[Same author repairs]
    FX -->|blocking logic fix| R
    FX -->|other repairs| VF
    R -->|clean| VF["verify: Primary checks the change<br/>in place against Done when"]
    VF --> SH{Grant covers the delivery step?}
    SH -->|yes| SP["ship: Primary or owner under quoted grant"]
    SH -->|no| UA[/User approves the uncovered step/]
    UA --> SP
    SP --> FIN[finish]
```

Owners: [`workflows/build.md`](../../workflows/build.md),
[`workflows/planned-build.md`](../../workflows/planned-build.md), [`actions/review.md`](../../actions/review.md),
[`actions/ship.md`](../../actions/ship.md). A third review round needs the user.

### Investigate, research, answer and review

These end in an answer, not a change. Investigate stops at a recommendation: a fix is new authority.

```mermaid
flowchart TD
    I["investigate: worker read-only,<br/>or Lead splitting evidence sources"] --> IV[Primary verifies decisive evidence]
    IV --> IR[/"Findings, uncertainty, recommendation. STOP"/]
    IR -. user's word .-> NB[build or planned-build]
    RS["research: worker, or Lead<br/>dividing sources"] --> RV[Primary reopens decisive sources]
    RV --> RA["Sourced answer; durable note promoted"]
    A1[answer: Primary reads, no session] --> A2[Records decision or follow-up]
    RW["review: fresh reviewer pinned to base and head,<br/>second provider on request"] --> RWV[Primary confirms serious findings]
    RWV --> RWD[/"Verdict. Posting waits for the user's yes per draft"/]
```

Owners: [`workflows/investigate.md`](../../workflows/investigate.md),
[`workflows/research.md`](../../workflows/research.md), [`workflows/answer.md`](../../workflows/answer.md),
[`workflows/review.md`](../../workflows/review.md).

### Incident

```mermaid
flowchart LR
    TR["triage: impact and relief options<br/>Primary or one worker"] --> UD{Urgent decision?}
    UD -->|yes| ASK[/Primary asks the user now/]
    UD -->|no| IN
    ASK --> IN["investigate: same worker continues<br/>or a fresh one starts"]
    TR -. authorized relief under its grant .-> RL[Relief applied]
    IN --> FX[A fix continues as build,<br/>under its own authority]
```

Urgency changes order, not review or release conditions. Owner: [`workflows/incident.md`](../../workflows/incident.md),
[`actions/triage.md`](../../actions/triage.md).

## Parallel work through a Lead

When Primary would launch two or more parallel workers, it assigns one Lead instead. The Lead dispatches within agreed
limits, deduplicates, keeps dissent and links, verifies the whole and hands Primary one integrated report.

```mermaid
flowchart TD
    P[Primary] -->|"brief: objective, limits,<br/>eligible pools"| L[Lead]
    L --> G1[worker or fast-worker 1]
    L --> G2[worker or fast-worker 2]
    L --> G3[worker or fast-worker 3]
    G1 -->|numbered report| L
    G2 -->|numbered report| L
    G3 -->|numbered report| L
    L --> C[Integrate: dedupe, keep dissent<br/>and source links, verify]
    C -->|one numbered report| P
    L -. needs_user decision<br/>at once .-> P
    P -->|separate reviewer when<br/>the Lead has no eligible route| RV[reviewer]
```

| Decision | Why | Owner |
|-|-|-|
| One writer per folder; parallel changes start from the assigned base | Conflicting edits cost more than they save | [`guides/delegation.md`](../../guides/delegation.md) |
| Children inherit no wider authority than the Lead | Grants stay where the user gave them | [`roles/lead.md`](../../roles/lead.md) |
| At its limit the Lead collects running work and asks Primary | Fan-out cost stays visible to the desk | [`guides/delegation.md`](../../guides/delegation.md) |
| The brief quotes every eligible route, names the constraint behind each one left out and points to the routing guide and comparison; the Lead chooses per child | A shortlist without a reason hides routes from every session below it, and a pool without the comparison is chosen by habit | [`guides/delegation.md`](../../guides/delegation.md), [`guides/briefing.md`](../../guides/briefing.md) |

## Independent review and verification

Review runs in a fresh, separate `reviewer` session, independent of everyone who made or watched the work. Neither an
in-harness pass nor advice substitutes. Verification is the owner's evidence check, matched to consequence.

```mermaid
flowchart LR
    W[Author's pinned head] --> RV["reviewer: facts-only brief,<br/>no author reasoning or verdicts"]
    RV -->|severity-ordered findings| O[Owner]
    O -->|fix or justify each finding| D[Dispositions]
    D --> PV["Primary verify:<br/>expected, observed, how to check"]
    PV -->|claims match evidence| OK([Credit])
    PV -->|gap in scope| O
```

| Decision | Why | Owner |
|-|-|-|
| Review is always a separate session | Fresh context is what makes a checker independent; an author judges its own work worse | [`guides/delegation.md`](../../guides/delegation.md) |
| Setup's reviewer rows tune cost and latency; a second provider for risky or multi-file changes | Independence is mandatory, extra cost is not | [`roles/reviewer.md`](../../roles/reviewer.md) |
| Proof is observed output, not confidence or votes; skips are not passes | A report is a lead until checked | [`guides/verification.md`](../../guides/verification.md) |
| For a change, compare pinned base and head and inspect dirty state separately | A dirty run cannot prove a clean pin | [`actions/verify.md`](../../actions/verify.md) |

## Task folders

A task's record and working files live together in the vault, so a link to the task finds everything it
produced. Older flat records finish where they are; nothing is converted.

```mermaid
flowchart LR
    O["open: mkdir local/work/id/<br/>record id/id.md"] --> B["brief-slug.md<br/>per assignment"]
    B -->|session cleared for the vault| T["report-slug.md and<br/>message-slug-rN.md<br/>in the task folder"]
    B -->|session without vault paths| S["staging folder<br/>outside Laima"]
    S -->|copied in on arrival or at finish| T
    T --> F["finish: staging removed,<br/>task folder kept"]
    F --> A["wrap-up: rename whole to<br/>archive/YYYY-MM/id/, never over a target"]
    LF["older flat id.md<br/>briefs in staging"] --> F2["finish and archive<br/>as a flat file"]
```

| Decision | Why | Owner |
|-|-|-|
| Primary orients from summaries, a log tail, live sessions and pending reports. Wrap-up reconciles every open task | Full histories crowd out current work. A silent exit or an old hold can precede the log tail, so delivery checks span the entire inventory | [Startup and compaction](../../AGENTS.md#at-the-start-of-a-session), [wrap-up](../../.agents/skills/wrap-up/SKILL.md) |
| The record is `<id>/<id>.md`; the folder's own files link relatively | `[[id]]` links resolve before and after archiving; `plan.md` and `report-build.md` repeat across tasks | [`local/work/AGENTS.md`](../../local/work/AGENTS.md#the-task-folder) |
| A session gets task-folder paths only when its route is cleared for vault data; otherwise it writes to staging | Hard wall 2 stays with the route, not the folder | [`launch`](../../.agents/skills/launch/SKILL.md) step 2 |
| A session writes only the files its brief names; Primary writes the record | Assignment slugs keep parallel sessions apart without locks | [`local/work/AGENTS.md`](../../local/work/AGENTS.md#the-task-folder) |
| One id in both layouts, a folder without its record or a symlinked folder is an error, not a guess | Archive and cleanup must never pick the wrong copy | [`check-vault`](../../.agents/skills/wrap-up/scripts/check-vault), [`open-tasks`](../../.agents/skills/wrap-up/scripts/open-tasks), [`log-event`](../../.agents/skills/wrap-up/scripts/log-event) |

## Reports and rollover

Every handoff writes the full report to disk and sends a short numbered head that points at it. The recipient
verifies sender, assignment and revision before acting, and opens the body only to check a decisive claim.

```mermaid
sequenceDiagram
    participant W as Worker or Lead
    participant D as Task folder (or staging folder)
    participant R as Recipient (Lead or Primary)
    W->>D: write report-slug.md, section "message-slug-r1.md"
    W->>D: publish message-slug-r1.md (status, five lines, evidence, needs)
    W-->>R: wake through the adapter's transport
    R->>D: read the head, then the linked section if a claim is decisive
    R->>R: verify sender, assignment and revision, then record the receipt
    Note over W,R: Corrections get r2, r3 ... A gap is recorded as missing before a later number is taken.
```

Owners: [`launch`](../../.agents/skills/launch/SKILL.md) § The report block,
[`launch/reference.md`](../../.agents/skills/launch/reference.md),
[`guides/context-handoffs.md`](../../guides/context-handoffs.md). Status: Implemented.

**Checkpoint restart** (Implemented). A session prepares a checkpoint near 80 model turns and stops by 100 or before
250k context tokens. The owner verifies the checkpoint against fresh output, compares it with the previous one and
restarts a fresh session only when the interval made progress. Owner:
[`launch/reference.md`](../../.agents/skills/launch/reference.md#checkpoint-restart) § Checkpoint restart.

**Primary rollover** (Implemented). When Primary itself is replaced, reports keep reaching whichever Primary holds
the vault, without pinning one session in every brief. The route is one typed line in the git-ignored
`local/Laima/primary-address`:

```mermaid
sequenceDiagram
    participant L as Lead or worker (task folder)
    participant D as Task folder
    participant A as primary-address (local)
    participant P1 as Old Primary
    participant P2 as New Primary
    P1->>A: set own route, only over the route it read
    L->>D: publish message-slug-r1.md
    L->>A: read the route only now
    L-->>P1: wake by the route's scheme
    Note over P1,P2: P1 stops and the listing proves it
    P2->>A: set own route over P1's (a second claimant from the same reading is refused)
    P2->>D: pending: heads of its launch lines' stems the record does not name yet<br/>(late ones of closed, unarchived tasks too)
    P2->>P2: verify each as an arrival, record it by file name,<br/>re-arm waits, re-point literal senders
    L->>D: publish message-slug-r2.md
    L->>A: read the route
    L-->>P2: wake
    Note over P1: a later turn's check shows another route: P1 touches nothing
    Note over L: Routes to a Lead, staging senders and older briefs stay literal
```

| Decision | Why | Owner |
|-|-|-|
| Between launch and report the recipient arms at most one background report wait and polls nothing; an external wait that must be acted on before the next orientation gets one watcher session, found in the listing and open records before another starts | A foreground or repeated check holds the user for news the wake brings anyway; a watcher's report wakes the recipient like any other, so nothing watches twice | [`launch`](../../.agents/skills/launch/SKILL.md) step 7, [`guides/delegation.md`](../../guides/delegation.md) |
| A sender publishes first and reads the route after | A handoff published during a change is found by the new Primary's scan or woken by the new route; none is lost | [`launch/reference.md`](../../.agents/skills/launch/reference.md#report-to-primary) § Report to Primary |
| Only the sole coordinator writes the route, and only over the route it read, under a lock | An observer never writes; two claimants from one reading cannot both win | [`launch/reference.md`](../../.agents/skills/launch/reference.md#primary-rollover) § Primary rollover |
| The record names each received head by file name; a head is a lead, not proof | A late duplicate wake and the next scan skip it, so each handoff is acted on once | [`launch/reference.md`](../../.agents/skills/launch/reference.md#collect-published-reports) |
| A stem is Primary's only by a Timeline launch line (`<slug> launched (…)`); a stem the record merely mentions is listed as uncertain, and launch step 5's `check-vault --launched <slug>` fails until the line declares the stem just launched | Prose about a launch or a Lead's child never makes Primary wait on or consume the child's work, nothing mentioned is hidden, and a launch recorded out of form stops at launch instead of surfacing as an uncertain handoff | [`launch/reference.md`](../../.agents/skills/launch/reference.md#primary-rollover) § Primary rollover, [`launch/SKILL.md`](../../.agents/skills/launch/SKILL.md) step 5 |
| A head published after close is listed as late and blocks archiving until recorded; `check-vault` reads a closed folder through `pending`'s own reading, so an uncertain head only warns | A wait route has no wait armed for a closed task; the next scan and wrap-up still surface it, with no wait for later numbers, and a Lead's child's report never blocks Primary's close | [`primary-address`](../../.agents/skills/launch/scripts/primary-address), `check-vault` |
| Every paste into an Orca terminal, `worker_done` from a Codex Primary's terminal included, follows a screen check of that exact handle | A draft at the prompt would be submitted; with no clear check the sender stops and leaves the file | [`orca.md`](../../adapters/multiplexers/orca.md#how-you-learn-a-session-finished) |
| A missing or malformed route sends nothing; the sender stops and the file waits on disk | A guessed route could reach the wrong session | [`primary-address`](../../.agents/skills/launch/scripts/primary-address) |
| Staging senders, older briefs and routes to a Lead keep literal routes | Wall 2 keeps vault paths from uncleared routes; Lead custody of children is unchanged | [`guides/context-handoffs.md`](../../guides/context-handoffs.md) |

## Safety floor

Two walls apply to every session and every step passes both; everything else is judgment. Owner:
[`AGENTS.md`](../../AGENTS.md) § Authority.

```mermaid
flowchart LR
    X[Any step] --> O{Irreversible or outward?<br/>merge, deploy, delete, push, post}
    O -->|yes| G{Explicit approval or<br/>matching standing grant?}
    G -->|no| HOLD[/"Hold; ask in Waiting on you"/]
    G -->|yes| PV
    O -->|no| PV{"Private data or secrets to a model,<br/>provider, search, report or outward target?"}
    PV -->|unauthorized or coverage unclear| STOP[/Stop before exposure/]
    PV -->|authorized or none| GO[Proceed, within any grant]
```

| Decision | Why | Owner |
|-|-|-|
| Exactly two hard walls: outward or irreversible actions, and privacy | Mistakes there cannot be undone; other rules wait for an observed miss | [`AGENTS.md`](../../AGENTS.md) § Authority |
| Chat posts are drafted for the user, never sent, whatever a note says | A post cannot be taken back | [`AGENTS.md`](../../AGENTS.md) § Authority |
| Approvals are asynchronous in **Waiting on you** | Independent work continues while the user decides | [`AGENTS.md`](../../AGENTS.md) § A task, start to finish |
| Planning grants no implementation; investigation grants no fix | Each change of authority is the user's | [`actions/plan.md`](../../actions/plan.md), [`actions/investigate.md`](../../actions/investigate.md) |
| Approving a delegation preview starts only the sessions it showed; an outward step it lists keeps its own grant | A plan the user saw is not a grant they gave, and a material change after approval goes back to them | [`preview`](../../.agents/skills/preview/SKILL.md) |

## Structure and decisions

Where each kind of file lives in the core and the vault, who writes it and where an ambiguous artifact goes:
[structure map](structure.md). The structural choices behind it, with alternatives and revisit criteria:
[decision records](decisions/README.md).

## History

The early drawings that led here, the preserved pre-preview v3 snapshot, and the updated editable topology diagram
with previews and text transcriptions: [design history](history/README.md).

## Reference

Research, alternatives weighed and review lessons from the redesign, dated and historical:
[design reference](reference/README.md).

## Changing these diagrams

Change the owner file first, then the diagram in the same commit. Keep each diagram to what a reader needs to follow
a path; leave the detail in the owner. Check that a block renders before committing: GitHub's preview, or
`mmdc -i <file> -o <out>.svg` from `@mermaid-js/mermaid-cli`.
