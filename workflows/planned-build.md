# Planned build

**Use when** a change needs its design agreed before it is made: several reasonable approaches, a design
decision in a risky area (authentication, payments, stored data, concurrency), work spanning several folders or
repositories, or the user asked for a plan. A risky change whose way is clear is a Build: its step 3 gives it a
reviewer session.

**Steps**
1. **Planner** (`roles/planner.md`): launch with the decisions the plan must make, the user's decisions already
   made, and the route for its questions. The route is a `question` report to you; it is an interview in the
   planner's own session when the user asks for one, or accepts your offer of one when the design is open and its
   questions depend on each other. When `local/Laima/user.md` names an interview skill, the brief names it, and you
   tell the user which tab to answer in. The planner writes the plan to a file in the task folder and reports.
   For planning that spans wide discovery, research, or several subsystems or repositories, step 1 may be a
   **Lead** (`roles/lead.md`) instead, read-only in the project with its children bound the same way and writing
   only the plan in the task folder. It names any child that drafted plan sections, proves every child it started
   released, and waits at the plan: planning grants no implementation, and steps 2 to 4 hold unchanged.
2. **Laima** answers a planner's `question` report from the record when it holds the answer; otherwise she asks the
   user. Record the question and cue before asking and record the answer before relaying it to the planner,
   as `local/work/AGENTS.md` describes.
3. **Laima** reads the plan: is it ready to hand to a builder who has none of the planner's context? The user's
   answers are applied, the representative case shows how to verify the result, and each decision still open
   names who decides it and the step it holds. After an interview, copy its questions and answers from the plan
   into the record. Send the plan back with specific gaps when it is not ready.
   For a risky or revised design, check the shape and proof called for by
   `roles/planner.md`, and confirm Locked constraints are separated from the Proposed approach. For a risky plan, or
   one the user's setup sends to review before approval, launch a
   reviewer on the plan first, chosen against the actual author of the pinned plan (for a lead, the lead and each
   child that drafted a section). On a framework or platform,
   its brief asks it to check the plan against the framework's own documented way, from the first-party source, and
   to sort each demand into code or tests the change ships, sized to the regressions the risk calls for, or evidence
   measured once for the rollout and kept outside the change; the builder's brief carries that split, since a
   one-time measurement written as product code grows the change without protecting it. Carry `roles/reviewer.md`'s
   necessity and seam check in the reviewer's brief so unneeded shared machinery or misplaced seams are challenged
   before approval. A finding names the broken
   requirement or operation and the smallest correction that keeps existing protections. A further pass needs a
   substantive risk or changed behaviour or evidence, and a materially revised design gets a fresh reviewer context.
4. **The user approves** the plan, changes it, or drops the task. Ask with the plan's summary in the question and
   the file's path, and your recommendation. Record the decision question and its cue before asking. Record the
   answer, pass any requested changes to the planner and repeat.
5. **Laima** checks the approved plan and copies its decisions and reasons into the record. Put the agreed check
   and its prerequisites in "Done when" and the builder handoff. Then apply `finish` step 4 to the planner, or to
   the planning lead: it does not carry over into the build on its own.
6. **Laima** continues with `workflows/build.md` from its step 1, with a fresh builder or lead, or the closed
   planning lead resumed from its recorded id with a widened build brief (`launch` § Resume a closed session).
   Give the builder the plan's path and what changed since it was written. Apply `launch` § The brief, Authority,
   using the plan and the task record. Carry each scoped decision and exact held step to the next builder,
   reviewer or delivery owner, including on resume. Check what changed before releasing the step. At Build's
   review decision, apply the same reason for a further pass as in step 3 here, within Build's own review gates.
   When a build gate invalidates a Locked assumption, return the Locked change to the user with the evidence
   and options; diagnostics to the same builder are Laima's recorded call.

**Ask the user** at the plan, always; when a planner asks what the record does not answer; then as in Build.

**Done when** as Build.
