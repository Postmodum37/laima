# Build

**Use when** the user wants a change and the way to make it is clear enough to brief.

**Steps**
1. `build`: one `worker` in the project's workspace, or a `lead` for integration, parallel pieces or co-design;
   handoff to Primary (a Lead's children hand off to the Lead).
2. `review`: a fresh, separate `reviewer` on the pinned head; handoff to the session that launched it (Primary for
   a solo worker's change, the `lead` for its own, which relays to Primary). That session verifies the findings and
   briefs repairs to the same author; blocking logic fixes get review again.
3. `verify`: Primary checks the change in place against Done when.
4. `ship`: Primary, or the owner under a quoted grant, delivers within § Authority; the user approves what no grant
   covers.

**Done when** the verified, reviewed change is delivered to the stage the grant allows and `finish` has run.
