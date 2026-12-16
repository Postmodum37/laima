---
name: finish
description: Use when a task's last step has reported, when the user says a task is done or should be dropped, or when a task found at wrap-up should be closed. Use step 4 alone to release an owned worker after its handoff or recheck it when a hold's release event arrives.
---

# Finish

A task is finished when every step below is done. Stopping before step 6 is normal while delivery waits on the user,
others or a release; the task stays open until you return here.

1. **Verify the work** against the conditions in "Done when" observable before delivery. Check the change in place
   (commit on branch, files in folder), check results, and review independence from the actual authors. Match the
   verdict to the delivery revision. For a Lead merge under grant, verify the grant, pre-merge evidence,
   reviewed head and actual merge commit, then check its effects in step 2 rather than repeating review or
   seeking approval again. If the head changed before shipping, hold shipping and read the diff. Credit an earlier
   review only if no blocking logic changed and both workflow and grant allow it. Otherwise, for a clear in-scope
   change, start the fresh independent review the workflow requires on the new head when authorized, without
   asking for a waiver. Verify required checks on that head either way. Respect review round limits and
   recheck authority for each step: a grant pinned to the old head does not transfer. Done when each condition
   has recorded evidence; otherwise take the next workflow step, asking only for unresolved choices or missing
   authority. A dropped task skips to step 3 with the reason.
2. **Deliver** per workflow, `AGENTS.md` § Authority and the project note (workflows add only what is specific to
   them):
   - Answers or findings go to the user (steps 4 and 6 check sent coverage before release or closure).
   - Drafted messages for others are delivered once saved in the record and the user is told where; sending is theirs.
     For text still in a live input, use step 4's hold.
   - For reviewed changes, tell the user the verified stage (local, PR or shipped) and who acts next.
     Local review can still leave a PR to open. Under an explicit local-only limit, surface that next step
     and wait for approval before pushing or publishing.
     Ship the project's way: PR pushed, opened, then merged (tell the user when ready); in-place
     (tell the user what changed and what was checked); or commit/push per project rules (tell the user where the
     change landed). Apply § Authority to each effect, including automatic releases. Before asking for or running
     a merge, check what the merge triggers on the target branch (deploy, release) and whether its checks currently
     pass (on GitHub, `gh run list --branch <branch> --limit 5`): a pre-existing failure there blocks post-merge
     release too. Include both if asking. Recheck the exact head before shipping and bind the merge to it;
     if it moves, return to step 1.
     A merge-triggered release must pass before the change is live:
     verify the merge commit, record `waiting_on` (repository, workflow, commit) and `not_before` (expected end)
     before steps 3 to 5, poll nothing, and tell the user: merged, not yet live. For when and how to check see
     [`.agents/skills/finish/reference.md`](reference.md#post-merge-release-wait); step 6 needs every release verified.

   Use project/user skills, commands and templates for delivery (PR text, release, issue updates) and satisfy the
   project note's § Done means and § Obligations. As soon as a required user decision is actionable, record the
   full question and `needs_user` (`local/work/AGENTS.md`). Clear any future `not_before` that would hide it.
   For a separate pre-merge gate see [Incomplete delivery](reference.md#incomplete-delivery-before-release).
   Log `asked` and ask with a recommendation naming the commit or files. Record the answer and clear that cue
   when settled. While delivery waits, run step 4 alone on workers with verified results or holds to recheck.
   Once delivered, run or read back any check in "Done when" that required delivery. Record the expected and
   observed result and where to verify it. Limit the conclusion to the audience and behavior the evidence covers.
   If the check fails or cannot run, report the gap and keep the task open with its next step and owner,
   unless the user takes it over.
3. **Copy out** before removing anything. Copy into the record: outcome with evidence, decisions with reasons,
   verification commands/results, each review finding in a line with its resolution, and follow-ups. Move any user
   deliverable named in "Done when" out of the task folder (to the user's location, else `local/` or the record) and
   record its final path. Read each brief against what its worker did: where the worker asked, misread, redid or went
   beyond the ask over something the brief could have settled, add a `lesson:` with the brief's words, what happened
   and the wording that would have settled it (the brief goes with the task folder in step 5). Done when the record
   stands on its own without transcripts or workspace, each brief has been checked against its reports, and no
   deliverable remains in the task folder.
4. **Release a worker** at handoff, delivery wait, or final cleanup. Verify the report against facts. Hand internal
   results to the verified next owner; once verified, preserved and handed on, an internal handoff does not wait on a
   user reply. Keep needed evidence; for a missing artifact, apply `launch` step 7 and hold handoff until recovered or
   replaced by a verified durable source.
   - For each result, decision or verified delivery/release outcome owed to the user, match the latest verified report
     revision (or step 2's latest verified facts where there is no worker report) against the actual final replies
     already sent for that task (Codex: harness adapter § Gotchas, Result delivery) before releasing the worker or
     closing the task. The check passes only when those clearly related sent finals together state each applicable
     element the latest revision or outcome establishes or leaves open: material findings, implications and why
     (decisive evidence, material scope or limits), the recommendation, and any outstanding user decision. Earlier
     claims superseded, contradicted or withdrawn by a later revision or outcome do not count: deliver the correction
     or withdrawal in a later sent final clearly tied to the task (without repeating unchanged elements already
     covered), and clear any moot decision cue while settling its `Q` entry. A concise synthesis — standalone or
     grouped — passes when it carries every applicable element (omit elements the source does not raise; no essays or
     invented questions). A status or headline aside omitting any applicable element fails, even with a report link or
     a `delivered` label or record note, because links and labels drop what the user needs to judge or decide. If any
     applicable element is missing — or a later revision or outcome adds, changes or withdraws one not yet in sent
     final text — record pending delivery, the revision or outcome reference and what is missing on the Timeline, keep
     the task open and hold the worker if present, deliver the missing synthesis or delta in your next final reply
     (recording `needs_user` per step 2 for any open decision), and recheck on the next turn or return. A duplicate
     notification or wake neither settles an undelivered revision nor calls for re-sending one those sent finals
     already cover. Once verified in sent final text, an eligible one-shot worker whose role lifetime has ended
     releases even while a recorded decision or follow-up keeps the task open. Before linking a report, save it where
     task cleanup and record rotation won't break the link.
   - Check the active step and role lifetime first. Keep the planner through plan approval and the builder
     through review and repairs, including a Lead filling either role. Record the hold. Before releasing a
     repair owner, save its session id, workspace, pin and next action for `launch` § Resume a closed session
     or a replacement brief if the work returns.
   - When delivery is still incomplete (pending approval, auto-merge queue or outside gate), follow
     [`.agents/skills/finish/reference.md`](reference.md#incomplete-delivery-before-release) before releasing.
   - Match the record to the live listing. For an owned worker already absent, verify that absence in a complete
     listing, recover the report and check any native dispatch per `launch` step 7. Record the evidence, not a
     release; keep unresolved handoffs or holds open. For a present worker check screen, last action and downstream
     references. If the user is reading or discussing, live input has text, the tab holds a decision/next action or
     the user asked to keep it, record address, use and release event in the Timeline; keep the parent chain of any
     held descendant. Ask when use or authority needs a decision.
   - Recheck at the recorded event (approval, next relevant turn/report, wrap-up); user-set holds release only on
     their stated event or instruction. For a window-watching hold, record on its Timeline line the latest
     observation's time and location at each handoff/recheck, and once the window ends, its final observation or
     uncovered interval before calling the window covered or releasing the worker.
     Close each eligible idle/ended owned session when handoff is complete, nothing is unreported, neither it nor a
     descendant is held, and workflow permits release (multiplexer adapter § Close a session), then verify the listing.
     A reviewer kept open per `workflows/review.md` stays open until its settled outcome is reported, verified and
     recorded. On every handoff and hold-release event (`answered`, `handed-off`, `finished`, `dropped`, `wrap-up`),
     record each affected owned worker on that line in today's log (`local/Laima/log/AGENTS.md` § Worker dispositions,
     including the already absent case).
   - When dropping a task or handling an adopted or unrecorded tagged session, follow
     [`.agents/skills/finish/reference.md`](reference.md#dropped-adopted-and-unrecorded-sessions).

   Done when the listing confirms eligible sessions closed, Timeline and today's log show each hold/release/recheck,
   the Timeline shows each window hold's latest or final observation or its uncovered interval,
   and the record shows any incomplete delivery's readback or owner. Retire stale launch instructions in the
   record. After verified final delivery and release, resume at the first unfinished step and finish this pass.
   If blocked, keep open with the next actor and trigger. Step 5 waits for all holds.
5. **Remove the workspace:** task-only artifacts (worktree, branch, reviewer copy) and task folder, after proving
   nothing is lost:
   - Task git worktree: `git status --short --untracked-files=all` is empty and `--ignored` holds nothing to keep.
     - For a standalone Review detached copy, check eligibility in
       [`.agents/skills/finish/reference.md`](reference.md#standalone-review-copy-cleanup).
     - Otherwise, run `git fetch --prune` where a remote exists. Where shipping to a remote, verify
       `git log --oneline HEAD --not --remotes` is empty or the project tool shows the merge (on GitHub,
       `gh pr view <pr> --json state,headRefOid` shows `MERGED` and `git rev-parse HEAD` — needed for squash/rebase
       merges).
   - Project-kept place (main checkout, kept worktree): in the state project rules require, nothing removed there.
   - Non-git: every builder-listed file is in the project folder and none exists only in the task folder.
   - Search other open tasks' briefs in the task folders from `local/Laima/setup.md` for paths into this workspace or
     task folder; if any match, follow
     [`.agents/skills/finish/reference.md`](reference.md#cross-task-workspace-references) before removing either.
   - Anything uncommitted, unpushed or unexplained stops step 5 and becomes a question to the user.

   Remove task-only artifacts (project's own command when available; `git worktree remove` without `--force` for a
   standalone Review copy), delete any merged local branch once no checkout is on it (`git branch -D` for
   squash/rebase-merged branches), remove the task folder, and clear `worktree`. Done when nothing task-only remains,
   the task folder is gone and `worktree` is empty; verify separately from step 4.
6. **Record follow-ups and close.** Before setting `closed` and `outcome`:
   - Apply step 4's sent-final coverage check to every result, decision or verified delivery/release outcome owed to
     the user — even with no worker, such as direct step 6 resume after a post-merge deploy (using step 2's latest
     verified facts where there is no worker report). If anything owed is uncovered, record pending delivery on the
     Timeline, leave `closed` and `outcome` empty, send the missing outcome or delta, and close on readback.
   - Give each accepted, unresolved obligation an open record (reuse or create one), adding the parent link in
     `source` while preserving provenance, recording actor/dependency, next verifiable step and dates, and linking it
     under Follow-ups. Carry any already-asked actionable decision's full question, decision-specific `due` and
     `needs_user` into its open record (`local/work/AGENTS.md`), leaving `needs_user:` empty on deferred/parked
     follow-ups not yet re-asked; then clear the parent cue. Optional ideas and settled evidence stay prose; lessons
     for later tasks start with `lesson:` under Follow-ups for `consolidate`.
   Done when sent-final coverage passes, every owed action links to its open record, parent `closed` and `outcome`
   are set, and `.agents/skills/wrap-up/scripts/check-vault --record <record file>` reports no error (and no
   unexpected `workflow-outcome-mismatch`).
7. **Log** `finished` starting the detail with the record's outcome and colon (`delivered:`, `answered:` or
   `failed:` with reason), or `dropped` with reason, plus evidence (use `--detail-file` for shell-sensitive strings).
   Where `local/.git` exists, commit the vault for undo:
   `git -C local add -A && git -C local commit -qm "<task-id> <outcome>"`. Without `local/.git`, commit nothing
   (it would hit the core repo) and say the vault has no history.
8. **Tell the user** what was delivered and where (`persona.md` § How you speak to the user). Prior sent finals
   already verified by step 4 or 6 satisfy this step: do not repeat an already-covered result or location on readback
   or a duplicate wake; report only new information (such as a newly settled drop, follow-up, or kept session).

Verified: 2026-12-16, Codex 0.178.0 and OMP 19.7.0 (offline skill listing, check-core, synthetic fixture); 2026-12-14, Codex 0.177.4 on Herdr 0.1.23. Not yet run: live delivery-substance replays and cases.md backlog.
