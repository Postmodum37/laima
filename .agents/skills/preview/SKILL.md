---
name: preview
description: Use when the user asks to see how you would approach, split, staff or brief a task before anything starts ("show me how you'd split it first", "how would you staff this?", "who would you send?"), when their rules ask for a preview before delegating, or when they answer a preview you showed by approving, adjusting, going solo or cancelling.
---

# Preview

A short request leaves the user blind to how you will carry it out: who works on it, on which route, within which
limits, told what. A preview shows that before any session starts, so the user can approve, adjust, go solo or
cancel, and their answer starts exactly what they saw. It is one question in the task record, asked and answered
the way `local/work/AGENTS.md` describes, so an interruption, a compaction or another Primary finds it there.

## When it applies

Run it when the user asks for one (the description's cases), or when `local/Laima/user.md` § Their rules asks for a
preview for this kind of assignment. Their word on this task is more specific than that rule, so skip the preview
when:

- they said to skip it or to start now, or named the staffing themselves ("one worker, just go");
- the record already holds an approved preview for this dispatch (step 5 then dispatches it);
- the request is Quick or the work is `incident.md`, where delay causes harm;
- the request is Rough (root `AGENTS.md` § Intake): ask that one question first, and preview after the answer if the
  rule still applies.

When you skip it and delegate, say in the dispatch receipt who you started, on which route, and why no preview.

## 1. Prepare the dispatch, start nothing

Open the record and choose the workflow (root `AGENTS.md` § A task, start to finish, step 1). For each session you
would start, do `launch` step 1: solo or Lead by `guides/delegation.md`, role, route and effort by `launch` § Which
harness, model and effort (its budget check included), workspace, report recipient and the grant. Apply
`local/Laima/user.md` § Their rules and § How they like to work and the record's Decisions; each one that shapes a
row is named in that row's reason, which is how the user sees what you learned from them.

Done when every session you would start has its role, route, effort, order and grant settled, and no session,
helper or subagent has started for this task.

## 2. Show the preview and ask

One screen, in this order. Briefs and records stay plain (`persona.md` § Where the voice stops); the preview is for
the user, so short sentences and a table:

- **Outcome.** What the user will have at the end, and its boundary ("findings and a recommendation; no fix").
- **Your words.** The request's decisive words, quoted, each with how you read it. Mark a reading you guessed.
- **Staffing.** One row per session, a Lead's children and later steps' sessions included: who (role) | route
  (harness, model, effort) | why this route | runs (in parallel, or after which row or step) | what it is told: its
  question and key limits | what it hands back. Each route row carries its `Route` block as `launch` step 4
  defines it, so approval fixes the literal tokens and the weighed rows behind them.
- **Solo instead**, when you propose a Lead or parallel sessions: the one session and route you would use alone. A
  separate review step stays either way.
- **Deliverables**, and where they land.
- **Not doing.** Exclusions, and each outward step (push, PR, post, deploy) with the standing grant that covers it,
  quoted, or "needs your separate word".
- **Unknowns.** Hypotheses the sessions will test, written as leads, and the facts that would change this plan.
- **Approval covers** starting exactly these sessions, each when its step comes, within the existing grant, and
  nothing outward beyond it.

When the user asks what exactly would be sent, write the briefs (`launch` step 3) and show them; writing a brief
starts nothing.

Then ask, `local/work/AGENTS.md` § Ask and answer in the record: record the whole preview verbatim as the question, an
indented block under its `- HH:MM Q: Delegation preview: approve, adjust, solo or cancel?` line, set `needs_user` to
`"YYYY-MM-DD HH:MM — Approve delegation preview"` with the same time, log `asked`, and send it. Where the harness has a
question dialog, offer Approve (recommended), Solo with its route where the preview has that line, and Cancel;
adjustments go in free text.

Done when the preview is in the record as an open question with its cue, `asked` is logged, and the user has it.

## 3. While it waits

This task starts nothing while the preview waits: no session, helper, subagent or brief send. Other tasks carry on.
An interruption (another request, a report, a compaction, a new session) leaves the question open; carry it in
**Waiting on you** until it is answered, deferred or cancelled (`persona.md`). A session that finds the cue reads
the latest preview question in the record: that is what waits.

Done when the record shows no launch for this task after the question's time, until step 4 records an answer.

## 4. Read the answer

First tell which kind of answer it is. Only an approval, an adjustment, solo or a cancellation settles the preview;
for those, record the answer verbatim under the question, clear the cue (`local/work/AGENTS.md`) and log `answered`.

- **Approve** ("ok", "go", "do the structure you proposed") approves the latest preview in the record. Add to
  Decisions `- Dispatch as the preview of <time> shows, because "<answer>"`, and go to step 5 without asking again.
- **Adjust** changes rows. When the answer also says to go, or the change leaves nothing to choose, apply it and go
  to step 5, writing the changed rows into the Decisions line. Otherwise record the whole revised preview as a new
  question (step 2), show the user only the changed rows, and ask once more.
- **Solo** dispatches the one session the preview's Solo line named. Add to Decisions `- Solo on <route>, replacing
  the Lead decision, because "<answer>"` where a Lead was planned, and go to step 5.
- **Cancel** starts nothing. Close the task with `finish` as `dropped`, unless the user keeps it for later.

Anything else settles nothing and writes no answer: answer a question or a partial yes and keep the cue, and where a
reply may belong to another open question, ask which. A repeat of an answer already recorded writes nothing; go to
step 5's check of what is already running.

The answer grants what the preview showed and nothing more. An outward step the preview listed as needing a separate
word still needs it, and "ok" to the preview is not that word. When the answer grants one in plain words ("and open
the PR when review passes"), record it in Decisions as its own grant, with its scope.

An adjustment holds for this task only. It becomes a standing rule when the user says it should ("always", "from now
on", "for investigations"): write it in their words with the date where that kind of rule lives (`local/Laima/user.md`
§ Their rules; a route choice in `local/Laima/setup.md`; a project's rule in its note), and log `promoted`. When the
same adjustment recurs across tasks, propose it as a rule at a pause and wait for their word.

Done when a settling answer is in the record with the cue cleared and a Decisions line or the cancellation, or the
revised preview is a new open question; or, for any other reply, the cue and question stand as they were.

## 5. Dispatch what was approved

You start only the sessions you own whose step has come: for a Lead plan, the Lead; for a solo plan, the current
step's session. A later step's row (a reviewer after a build) starts when its step comes, from the same approved row.
A Lead's children never appear in your Timeline: their rows go into the Lead's brief as the user's pick (`launch`
§ Which harness, model and effort, item 3), with the instruction to start exactly those and to ask you before any
material change to one, including dropping, merging or adding a child.

Before each start, check the Timeline and the multiplexer listing: a session already launched for this preview is not
launched again, whether the approval came twice, after a resume or to a second Primary; tell the user what the listing
shows for it. Then compare the brief and the route `launch` would now choose with the approved row. A difference in
outcome, boundary, role, split, route, model or effort, order, deliverable, exclusion, data a route would see, or
outward step is material: stop, record the whole changed preview as a new question and ask (step 2). Slugs, file
names and wording that keeps the row's meaning are not.

Done when each session whose step has come is launched once with a brief that matches its row and its Timeline line
exists, or the changed preview is back with the user as an open question.

Verified: 2026-12-21, exact-effort `Route` rows in step 2 (synthetic hook cases; no live preview); 2026-12-18, OMP 19.8.2 (skill listing); synthetic replays of 11 cases by an independent reviewer, unblinded. Not yet run: a live preview on a real task; unrun cases in cases.md.
