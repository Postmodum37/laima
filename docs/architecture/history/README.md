# Design history: early drawings

Three Excalidraw drawings from the redesign that led to the current architecture. They are history: they show the
options considered and why the design moved, not how Laima works now. For the current design see
[the architecture index](../README.md); where they differ, the index and its owner files win.

Each drawing is kept as an editable `.excalidraw` source and a static SVG preview. Open a source in any Excalidraw
editor (the web app's "Open", or an editor plugin) to change it; the preview is a plain render for reading here and
does not update itself. The first two are large: open the preview link to read them at full size. Below each preview
is a text transcription with the same flow, for screen readers and search.

Before they entered the core, the sources were cleaned: deleted elements, links into a private notes vault, editor-only
fields, timestamps and the saved view position were removed, and first-person margin notes were rewritten as neutral
design notes that keep their content. The shapes, arrows and other labels are as drawn, misspellings included.

## 1. Three topologies (`laima-flow`)

[Source](laima-flow.excalidraw) · [Preview](laima-flow.svg)

![Three early topologies and the gate sketch](laima-flow.svg)

The top half compares three ways to organise sessions, each with the same example of three tasks; the bottom half
sketches the gate that became today's Quick vs Task intake.

- **Leads as mini-orchestrators.** Laima creates a session for each task; that session becomes a lead, decides
  "quick or workflow", and either does the work or runs a workflow (investigator, planner, builder). Laima hears only
  from leads.
- **Self-sufficient sessions.** Laima decides what each task needs (quick, medium or hard), starts the sessions and
  does not keep a tab on them; it periodically reads the task records and reports.
- **Flat.** Laima decides what it needs and every spawned session reports straight back to it; a work or lead session
  asks "workflow or difficult task?" and either does the work itself or uses helper sessions.

```mermaid
flowchart TD
    R([Request]) --> G{Gate: kind of task, scope, urgency,<br/>workflow and roles, worth blocking?}
    G -->|quick| Q["Laima does the work itself, no new session<br/>(open question then: still keep a record?)"]
    G -->|proper task| T["Task (Lead) session: sees the task to the end,<br/>reports when finished, stuck or needing confirmation"]
    T --> TR[Task record: folder of .md records plus daily logs]
    T --> EX["Examples: one investigation session; several explorer sessions;<br/>plan, build, review, ship and verification sessions"]
```

What changed since: Leads became optional, used for integration, fan-out or co-design rather than for every task;
sessions report through numbered files and a wake rather than periodic reading; and decisions always reach Primary.

## 2. Five task flows (`task-flows`)

[Source](task-flows.excalidraw) · [Preview](task-flows.svg)

![Five early task flows](task-flows.svg)

Each box stood for a step with a short note of its own.

```mermaid
flowchart LR
    subgraph Basic
        P1[Plan] --> D1{Plan highly complex<br/>or uncertainty high}
        D1 -->|No| B1[Build] --> R1[Review] --> S1[Ship] --> V1[Verify] --> O1[Report]
        D1 -->|Yes| X1[Report]
    end
    subgraph Investigation
        I2[Investigate] --> A2{Issue actionable}
        A2 -->|No| X2[Report]
        A2 -->|Yes| C2{Issue complex}
        C2 -->|Really complex| Y2[Report]
        C2 -->|Yes| P2[Plan] --> D2{Plan highly complex<br/>or uncertainty high}
        D2 -->|Yes| Z2[Report]
        D2 -->|No| B2
        C2 -->|No| B2[Build] --> R2[Review] --> S2[Ship] --> V2[Verify] --> O2[Report]
    end
    subgraph Quick
        U3{Urgency} -->|High| T3[Triage] --> F3{Confidence}
        U3 -->|Low| P3[Plan] --> F3
        F3 -->|Low| R3[Review] --> B3
        F3 -->|High| B3[Build] --> S3[Ship] --> V3[Verify] --> O3[Report]
    end
    subgraph Research
        Q4[Research] --> V4[Verify] --> O4[Report]
    end
    subgraph Explore
        E5[Explore] --> K5[Consolidate] --> V5[Verify] --> O5[Report]
    end
```

What changed since: the steps became the nine actions; decision diamonds became judgment inside actions and
workflows; Report became the numbered handoff every session writes; urgency became the incident workflow; and review
became mandatory and separate for every change instead of a branch taken on low confidence.

## 3. Refined topology (`laima-flow-refined`)

[Source](laima-flow-refined.excalidraw) · [Preview](laima-flow-refined.svg)

![Refined orchestration topology](laima-flow-refined.svg)

The drawing that bridged the sketches and the current design. Its own header marks it a proposed target, non-binding
until the workflows aligned with it.

```mermaid
flowchart TD
    P["Primary: router, sole vault writer, supervisor"] --> G{"Gate: workflow first, then topology per phase"}
    G -->|1. active harm| TR[Harm-first triage]
    G -->|2. read-only local answer| Q["Quick: no session, no edits, no record<br/>re-enter the gate after 2-3 min or on an edit"]
    G -->|3. single-track step| D["Direct role session, Primary supervises<br/>investigator never auto-builds<br/>small build checks shaky assumptions first<br/>cold review in a fresh session"]
    G -->|4. fan-out, integration, co-design| L["Phase Lead: filters routine child reports,<br/>forwards needs_user at once"]
    L --> PA["Pattern A: parallel gatherers, Lead dedupes,<br/>keeps dissent and links, verifies, reports"]
    L --> PB["Pattern B: planner, Primary verifies and user approves,<br/>fresh builder, fresh independent review, authorized ship"]
    D --> H["Numbered handoff to Primary:<br/>message-*-rN.md head plus keyed report section"]
    L -->|filtered reports and needs_user| P
    H --> P
```

Guardrails it named: Primary owns approval and supervision; a Lead filters chatter, never visibility; one brief
envelope and fresh review; self-indexing numbered handoffs. Most of it is now implemented; workflows took over the
"workflow first, then topology per phase" gate.
