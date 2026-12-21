# Trigger cases: launch

Should start the skill:

- "Fix the flaky login test in the web app." (a change needs a worker)
- "Find out why the nightly job got slower."
- "Keep an eye on the session I started in the other tab."
- "The reviewer wants changes; get the worker back on it." (resume from its session id)
- "Start a FreeHand terminal investigator, freehand, gpt-6.2-sol, high, on the auth bug." (explicit terminal route)
- "Resume freehand:20261210-120000-abc123 with the corrected brief." (resume from its session id)
- "Have the FreeHand lead start one supervised Muse child, collect its report and release it." (child start)
- "Run three investigators in parallel on these three logs." (step 1 hands parallel workers to one Lead)
- "Research which backup tool fits; it is not about any project." (`project: none` on the supervised route)

Near misses, with what handles each:

- "What is the worker doing?" → look at the sessions; multiplexer adapter § Read a session.
- "What does the registry say about the web app?" → Answer workflow.
- "The worker says it's done." → check the report, then the next action or `finish`.
- "Is the ChatGPT window nearly out? Check FreeHand's remaining quota." → adapter § Remaining usage; no session starts.

## Not yet run

- Step 1 holding every start for a task while its delegation preview waits, then launching what the approved
  preview shows, on a live task.
- A Report to Primary brief for a sender that is not Orca supervised, without the exit 8 line, and its exit 7
  screen check after a Primary in an Orca terminal takes the route.
- Report to Primary across a rollover (`docs/testing.md` § Primary rollover): late lookup on each scheme, a claim
  refused over a live Primary, `pending` collecting a gap head, rearmed waits, an Orca `--native` sender, an
  Orca terminal Primary whose handle changes during the sender's screen check, a Codex Primary in an Orca terminal
  (`--native-term`) and a `late` head published after its task closed, before wrap-up.

- Step 2 naming a staging folder for a session not cleared for vault data and step 7 copying its report into the
  task folder, again after a later handoff extends it.
- Ordered multi-pool fallback keeping raised effort, and a fallback entry with its own effort.
- A step row chosen over the role's plain row, and the plain row when the step row's condition fails.
- A harness named alone with one eligible route, and with several (asks for the whole choice).
- Mandatory route versus a reservation: hold that step. Skip an ineligible temporary preference instead.
- Launch under the setup's cost guard: inferred versus confirmed cell, out-of-scope use and costly fallback
  with headroom. The consent choice alone does not verify dispatch.
- Mode changes and bounded observer launch: verify effective settings, recipient and release owner.
- Cross-family reviewer after worker fallback.
- `Today's rule` overriding a project pin.
- Resume usage refresh.
- Budget gate before an `xhigh`/`max` or paid-pool launch on a stale reading; ground check (host timezone, live
  precondition, exit states) in a brief; a long user wait defaulting to done-and-stop; `check-vault --record` at
  launch catching a missing session id, and `--launched` catching a launch line out of form on a live
  launch.
- Resume held at an account dialog.
- Moved setup, registry and private roles.
- Project-kept worktree.
- Refused worker send.
- Worker question dialog answered from the record.
- Worker wait for Laima's dialog in a real brief.
- Exclusive Herdr terminal prompt fallback and cmux hook send block.
- Report block's subagents line.
- Live end-to-end execution of a Lead brief carrying an optional bounded child envelope (concurrency cap, child or
  wave budget check-in, pre-checked quoted pools, fix-pass cap, optional named children, solo election without quota
  or duplicate work) with the lead as report recipient and release duty, pure single-operator vs mixed release
  (independent read-only preflight checks alongside sole-actor production actions and approvals), and a missing `lead`
  setup row held and asked rather than substituted with `worker` (static before/after brief-writing replay run on
  broad sweep, focused fix, separate slices, pure single-operator release, restricted pool and solo election; mixed vs
  pure release covered statically after repair).
- Numbered second brief.
- Distinct handoff references in repeated cmux sends.
- Untrusted-folder `agy` launch without brief.
- Single-provider usage read for the budget check.
- Recreated worktree at resume.
- Typed-first command with follow-up brief, rule-derived launch/resume flags, deferred-send retry and combined
  readiness check.
- Late tagged copy after file recovery on a non-Rex transport.
- Addressed exchanges on cmux and native Orca inbox delivery; agy wait on Herdr; queue delivery
  across sandbox or host boundaries.
- An addressed Codex report after a real `/new`, `/resume` elsewhere or `/fork`, and explicit transfer to a second UUID.
- Live file collection by the same UUID after resume, with a second conversation checking before and after transfer.
- A terminal-addressed Claude worker repeating the idle lookup after a correction, binding against new output on an
  active coordinator, a live thread switch, and a coordinator subagent created during the matched turn holding the wake.
- Live scoped authority across handoffs and resume, including a Lead doing the work and briefing its own reviewer.
- Prospective build comparison for caller-grounded briefs.
- Published reports: a replacement or resumed assignment's next stem; an agy coordinator's turn-start collection;
  a coordinator stopped between acting on a receipt and recording it; a worker under another multiplexer publishing
  to a Rex coordinator.
- Brief items 2 and 7: keeping unverified investigation guesses out of settled shapes, and naming parent-directory
  rules, local overlays and nested subfolder `AGENTS.md` files for harnesses that do not auto-load them.
- FreeHand terminal fallback remainders: authorized pre-trust of a resolved owned folder, and the trust-dialog stop
  with nothing sent into it. (The terminal contract itself was smoke-tested in an owned tab; that is not a whole
  `launch` skill live test.)
- FreeHand resume variants not tried: headless `-p --resume`, `--fork`, and provider flags on resume.
- A FreeHand lead's supervised-child variants not tried: a busy or drafted prompt, a failed child, and a duplicate
  or lost receipt; automatic wake into a FreeHand turn likewise unestablished.
- Explicit `auth: chatgpt` beside a custom base stays *(read, not run)*; it must not be live-tested with a real
  sign-in.
- Live bounded restart with a held repair owner; a worker without counters on non-code work; two flat
  checkpoints escalating instead of a third attempt, versus a newly passing test or verified work item.
- § Which harness, model and effort items 1 and 3 explicit-effort discriminating cases: an explicit `xhigh` pick
  tested against (a) a route whose CLI rejects `xhigh` above `high`, (b) a route that accepts the `xhigh` flag or
  echoes the label while mapping it onto effective `high` (such as `deepseek-flash`), (c) a route whose effective
  `xhigh` support is unverified, and (d) an eligible route that delivers true effective `xhigh` — (a), (b) and (c)
  all hold before selection/commitment and ask, while only (d) commits; contrast with a tier-derived effort above
  `high` capping to `high` on an otherwise eligible route. Also item 4 consulting `docs/model-routing.md` when
  translating effort levels across harnesses or proposing a change to a row.
- § Which harness, model and effort items 1, 3 and 4 on a pool (`docs/testing.md`, Route choice within a pool), live:
  two tasks of different difficulty from one pool landing on different routes with the comparison rows cited; a
  route dropped only with its constraint named; a Lead's brief quoting the whole pool, and the Lead and a worker
  choosing a child and a helper from it; a partial pick that several pool routes fit still asking for the full
  choice.
- Live fallback after a provider refusal (routing replay passed): the exempt route skips the manual spend check.
  A fallback to a different paid route still requires its own live check.
- Step 1's Lead-or-solo decision recorded in Decisions, on a request for parallel workers and on a bounded fix.
- `project: none` start in a workspace registered over the task folders, on a multiplexer other than Orca.
- A held native `ask` relayed to the user across a coordinator turn end.
- A worker run on a replacement brief written to `guides/briefing.md`'s settled-only-by-the-user rule; step 3 replayed
  on the
  capable coordinator model rather than a probe model.
- `check-launch-route` installed and live under a Codex Primary on Herdr: a missing or mismatched block denied
  before dispatch, a valid block launching, the `LAIMA_SKIP_ROUTE_CHECK` break-glass, a Lead child's block found
  in its report, and agy/FreeHand/Codex argv forms beyond the synthetic cases in
  `docs/testing/scripts/test_check_launch_route.py`.
- Step 7 between launch and report on a live wake route: one armed background report wait, the turn ended, no
  repeated status, screen or file check; "tell me when it's done" answered by the wake; one watcher, found in the
  listing and open records, for an external wait that must be acted on before the next orientation.
