# Orchestration Topology — Proposed Target (ADR, Not Runtime Instructions)

> **Status:** Proposed target / Architecture Decision Record (non-binding until operational validation).
> **Authority:** Current `AGENTS.md`, `workflows/`, `roles/`, `.agents/skills/`, and `adapters/` govern live sessions.
> This document changes no authority, grants no deployment/write permissions, and is not loaded at startup. It serves
> as the visual and structural north star until the corresponding workflow and role contracts are updated to match.

## 1. Core Principle: Workflow First, Topology Per Phase

Choose the workflow first (`workflows/`). At each step, pick the smallest session shape that earns its cost:

- **Primary Laima** (router and user desk; recommended `high-tier + medium effort` in user setup) handles read-only
  local answers and owns the task record, user decisions, independent supervision, and phase boundaries.
- **Direct role session** (default for single-track work): Primary supervises the step directly — no pass-through
  Lead forwarding work to a single worker.
- **Phase Lead session** (optional replacement for a step role): used *within* a phase when parallel fan-out,
  multi-source integration, or interactive co-design justifies a dedicated orchestrator.

```mermaid
flowchart TD
  U[User Request] --> P[Primary Laima Session<br/>Router, sole vault writer & supervisor]
  P --> G{Gate<br/>Workflow · Harm/Urgency · Scope}

  G -- "Answer-shaped local read/lookup" --> Q[Primary Handles Directly<br/>Read-only · No task record]
  Q -. "2–3 min cue / scope grows → re-enter Gate" .-> G

  G -- "Single-track step (default)" --> D[Direct Role Session<br/>Investigator / Researcher / Planner / Builder]
  D -- "Numbered handoff → Primary" --> P

  G -- "Fan-out / integration / co-design phase" --> L[Phase Lead Session<br/>Plan Lead · Explore Lead · Build Lead]
  L -- "Filtered handoffs & escalated needs_user → Primary" --> P
  P -. "Independent screen/hold inspection & recovery" .-> L

  subgraph Planned["Planned Change Lifecycle (Primary Owns Phase Boundaries)"]
    direction LR
    PL[Planner or Plan Lead<br/>+ optional plan challenge] --> AP{User Approval<br/>& Primary Rebrief}
    AP -- "Approved" --> BL[Builder or Build Lead<br/>single brief envelope]
    BL --> RV[Fresh Independent Review<br/>bounded fix loop ↔ Build]
    RV --> SH[Authorized Ship<br/>warm Build/Lead]
    SH --> VF[Verify Original Goal<br/>expected / observed / access]
  end
```

## 2. Route Rules & Guardrails

1. **Quick (Answer-shaped read-only):**
   - Covers local reads, lookups, and quick fact checks with no durable decision, follow-up, or file edits.
   - No task file and no non-standard log event (`log-event` and `check-vault` grammars stay intact). Any durable
     decision, follow-up, wait, or code change takes the applicable workflow (`workflows/build.md` for edits, keeping
     record, pin, checks, and fresh review).
   - Use ~2–3 minutes as a reassessment cue at the next safe point to **re-enter the Gate** before crossing scope.
2. **Direct Role Session (default):**
   - Primary supervises `Investigate`, focused `Research`, or a clear small `Build` (plus qualifying cold review)
     directly without a pass-through Lead.
   - Every direct role reports back via its assigned numbered handoff route (`launch/SKILL.md`); Investigation and
     Research each terminate cleanly in a report and never auto-authorize edits.
3. **Phase Lead Session (context filter, never a blind spot):**
   - Spawn a Lead *inside* a phase that genuinely needs coordination: parallel `Explore`/`Research` fan-out,
     multi-slice `Build` integration, or interactive planning/co-design.
   - **Never one continuous Lead across plan approval:** a planning Lead is read-only, returns its verified plan,
     releases children, and stops. Primary verifies the plan, gets user approval, and issues a fresh Build brief (to a
     Builder or Build Lead).
   - **Filter routine chatter, never visibility:** children report to their Lead (one assigned recipient, never two
     competing inboxes), and the Lead forwards only filtered reports and immediate `needs_user` escalations to
     Primary. At launch, every child's brief, recipient, expected message path, and handle are recorded so Primary
     can independently inspect live screens, surface stranded user blocks, and recover if a Lead compacts, stalls, or
     exits.
4. **Helpers & Sub-agents (one envelope, strict independence):**
   - Own-harness sub-tasks remain an implementation detail with the same or narrower authority (read-only by default;
     no independent mailbox actions, shipping, or recursive sub-delegation).
   - Other model or harness sessions use the visible tracked route under **one brief budget** covering descendants,
     replacements, and waves (concurrency, total dispatches, permitted pools, checkpoint/stop bounds).
   - **Review independence is non-negotiable:** review requires fresh context (separate session where the workflow
     calls for it); no review helper may inherit author history or read the author's verdict.

## 3. Targeted Workflow Deltas

Only the concrete missing behaviors are promoted into existing workflows (no new workflow files, no bypass of review
or deployment authority):

- **Harm-first `Urgency / Triage` (intake):** when delay itself causes active harm (e.g., spreading outage), capture
  impact, affected audience, safe workaround, and remaining risk before deep diagnosis. Never waives review or
  deployment grants.
- **Targeted pre-build approach check (`Confidence`):** when a quick response rests on a named shaky assumption, run a
  targeted check or fresh approach review *before* implementation (never skipping final code review).
- **Authority vs technical complexity (`Investigate` handback):** distinguish a direct fix, a design plan, and an
  unresolved scope/ownership decision (naming the decider and recommendation).
- **Access-to-audience & original scenario (`Ship` vs `Verify`):** when user/recipient access is the goal, include
  intended audience access and a safe original-scenario verification in `Done when` so a deployed-but-disabled change
  is never marked verified.
- **`Explore` landscape framing (`workflows/research.md` step 1):** allow a bounded map of directions and open
  questions as the goal, preserving dissent, source links, and contrary evidence through consolidation.
- **Gatherer default (user setup, not core YAML):** `small/low-tier + medium effort` for bounded `Explore`/`Research`
  gatherers; on the first coverage miss, absent counter-search, or bad citation, rerun only that slice once at `high`
  effort on the same tier (return to Lead if reasoning still fails).

## 4. Self-Indexing Handoff Sharing (Markdown-Only)

No global `index.md`, append-only daemon ledger, or shared manifest edited by siblings. Use the existing numbered
handoff as the index:

1. **Brief = input index:** inline ask, acceptance checks, grant/stops, recipient, and run bound, plus pointers to the
   approved plan revision and relevant stable headings (never the private vault record).
2. **Numbered message = head:** `message-<stem>-rN.md` carries status, actual result/question, evidence locator, and
   `Needs`.
3. **Keyed report sections:** inside the existing `report-<stem>.md`, the author adds one uniquely titled section per
   handoff (`## message-<stem>-rN.md`) linking basis sections and child dispositions.
4. **Read by need, verify facts:** recipients match task/sender/number/pin, read the referenced section, and check
   primary evidence; reviewers always receive an independently prepared facts-only brief (never the author's report
   or index). Primary copies durable decisions, checks, outcome, and follow-ups into `local/work/<task>.md` before
   `finish` retires the disposable task folder.
