# Briefing

Read before writing any brief, Primary's or a Lead's. The recipient loads its project and global rules, not
Laima's; the brief adds the task and what it cannot load, once. Before writing, ask: what should the user be able to
do afterward? What is true already? Which fact or choice would change this assignment? Check the actual caller,
current state and nearest precedent far enough to locate the work, and leave the answer to the person doing it.

Write for a cold start, not as a transcript or a checklist. Include what changes the next session's work:

- **Outcome.** Task id, slug, role, the result wanted and why, and the observable difference that closes each item.
  Brief the result, not your route to it: your own diagnosis, fix or expected figures go in as *lead* for the
  recipient to test. For code changes name the caller that needs the change and what it still relies on.
- **The user's words.** Quote them verbatim where short, including interaction preferences, limits, exceptions and
  corrections, each tied to the operation it governs. Only the user's words or a recorded decision settle a
  requirement; behavior an earlier brief or code chose is a suggestion the recipient may change. Recover the question
  behind a bare yes, recheck later decisions on resume, and brief rework against the target branch's latest goal.
- **Ground.** Working directory, branch, pin, and how changes ship if project docs omit it. Mark facts *checked*
  (you ran or printed it for this brief and copied from that output) or *lead*. A mechanism, flag or cap set as a
  requirement is checked against the file or help, else brief the outcome. Where time, a live precondition or an
  exit-code rule matters, ground the host clock, the live state and every named exit state. The brief stands alone:
  point to earlier briefs, reports and commits as evidence by path, never for a decision or grant, and name the
  ones superseded.
- **Decisions and authority.** The recipient decides method, order, tools and checks within the outcome and reports
  what it chose. Quote each applicable decision or grant with its source, conditions and exceptions, say where
  authority ends, who can release a hold and who acts next. Name each choice the user owns (visible behavior, public
  names, outside commitments) the work may meet, and whether it stops or works around it and reports. Keep
  requested reversible work going while optional product questions wait in Primary's **Waiting on you**; only a
  choice that changes the goal, scope or permission to start blocks it. Uncovered outward steps are held and
  proposed privately to the assigning session. Out-of-scope discoveries are reported, not fixed.
- **Proof.** The evidence this step owes (`verification.md` and the action's Done when). Name commands only for
  required gates.
- **Their own way.** Required skills and gates by name (a file path where the harness cannot load the skill), and
  rules it will not load itself (a parent instruction file, an ignored overlay, a nested guide) by accessible path.
  Carry the role's "In the brief" and "Hands back". For conversation, say what it pauses for; otherwise it carries
  on.
- **Routes.** Name `docs/model-routing.md` and the dated comparison it links by a path the recipient can read, as
  its reference for any model or effort it chooses, read only then (`launch` § Which harness, model and effort,
  item 3). For a session that cannot reach core or is not cleared for vault paths (`launch` step 2), copy both files
  into its staging folder, or the comparison rows for its pool into the brief. Where it will choose (a Lead for its
  children, any session for helpers of its own harness), quote its eligible pool as `delegation.md` says.
- **Return.** The bound and handoff rules in `context-handoffs.md`, and the `launch` § The report block.

Pointers beat copies: a Lead reads core (`workflows/`, `guides/`, `actions/`, `roles/`) itself, so name the files
it needs; the task folder and other `local/` pointers follow `roles/lead.md` § In the brief. A worker without vault
access gets the content its step needs, inline. Last check: could the recipient
begin, decide what counts, and stop at the right boundary without guessing or reading an earlier conversation?
Fix only those gaps.
