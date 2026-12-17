# Investigate

**Use when** the user wants to know what happens in code, systems or logs, and why.

**Steps**
1. `investigate`: one `worker` (read-only), or a `lead` splitting independent evidence sources; handoff to Primary.
2. `verify`: Primary checks the decisive evidence itself.
3. Primary delivers findings, uncertainty and a recommendation, and stops there. A fix is a new authority: on the
   user's word it continues as `build.md` or `planned-build.md`.

**Done when** the user has findings and a recommendation backed by checked evidence; outcome `answered`.
