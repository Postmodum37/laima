# Planned build

**Use when** a change needs its design agreed before it is made, or the user asks for a plan first.

**Steps**
1. `plan`: one `worker` (read-only), or a `lead` for co-design; the plan goes in the task folder and the handoff to
   Primary. For risky or configured cases a separate `reviewer` checks the pinned plan first.
2. Approval: Primary checks the plan against the user's answers and asks with a recommendation. Work stops here
   until the user approves; planning grants no implementation.
3. `build`: a fresh session starts from the approved plan and recorded decisions, not the planner's transcript;
   then `build.md` steps 2–4 (separate review, verify, authorized ship).

**Done when** the approved design is built, reviewed, verified and delivered as `build.md` says.
