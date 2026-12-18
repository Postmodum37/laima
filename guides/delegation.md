# Delegation

Read when choosing who carries a task or an action. Choose by responsibility, not number of commands. Check
`launch` § Which harness, model and effort against setup for every route, children and fallbacks included, and
choose each there from the whole eligible pool by what the task needs; missing required coverage goes to Primary,
not a guessed replacement.

- **Solo worker:** single-track work one session carries to a verified result (a bounded fix, one investigation,
  a serialized single-operator release). Dispatch `worker`, or `fast-worker` for mechanical work with an obvious
  check. A later independent gate alone doesn't warrant a Lead; Primary arranges that gate.
- **Lead:** integration of several pieces, fan-out (including whenever you are about to launch two or more parallel
  workers yourself) or co-design across sessions. A mixed release's independent read-only checks count as a piece;
  production actions and approvals stay with the sole authorized actor. Assign one `lead` through delivery with the
  objective and limits, not a sequence of child launches. It reads core and the vault pointers its brief names
  (`roles/lead.md`), works solo where its model and effort fit (especially coupled changes and state-sensitive
  steps), delegates separable mechanical work to `fast-worker` and uses `worker` for judgment or depth beyond its
  own route.
- **Watcher:** an external wait (a CI run, a deploy, a soak) that must be acted on sooner than the next orientation
  would see it, such as the user asking to hear the moment it ends. Otherwise the record's `not_before` carries the
  wait and no session runs (`finish`). One `fast-worker` per target waits on the tool's own wait or event, reports
  through its report block on the event, a failure or its deadline, and stops; that report wakes you like any
  other, so you keep no wait of your own on the target. Its launch line names the target. Before starting one, look
  for a live watcher on that target in the session listing and the open records (a Lead's in its report): one found
  is the watcher, and a changed deadline or question goes to it by its addressed route, as a correction to an active
  brief (`launch`).
- **Review** always runs in a separate, fresh `reviewer` session independent of everyone who made or watched the
  work. Neither an in-harness pass nor advice substitutes. Setup's reviewer rows tune cost and latency (a fast
  default, raised effort or a second provider for risky or multi-file changes). If the Lead lacks an eligible
  route, it returns the pin to Primary and delivery holds for review.

For a Lead's children, agree eligible purposes and pools, concurrency, dispatch check-in and fix limits under the
grant. Quote every route that passes eligibility for those purposes, and each one you leave out with the constraint
that removes it (a user limit, privacy, a project pin, tools, independence, budget): the Lead chooses per child
from what you quote, so a route dropped without a reason is one no child can take. Allow fewer children or none,
and name any other constraint that narrows the grant.
At the limit the Lead collects running work and asks Primary before more starts. Keep credentials, production
actions and approvals with the authorized actor. One writer per folder; separate parallel changes at the assigned
base. Integrate and verify the whole before delivery.
