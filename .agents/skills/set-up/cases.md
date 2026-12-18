# Trigger cases: set-up

Should start the skill:

- "Set yourself up." (first run; `local/Laima/user.md` does not exist)
- "Start tracking the billing repo too."
- "I installed Codex yesterday, pick it up."
- A session starts and `local/Laima/setup.md` is missing.
- "I just pulled the latest Laima core on this machine, bring my vault up to date."
- "Sync my local setup after git pull — check for new roles or template sections."

Near misses, with what handles each:

- "What projects do you track?" → Answer workflow; read the registry.
- "Remember that I prefer small pull requests." → edit `local/Laima/user.md` (rules in `local/Laima/AGENTS.md`).
- "Change how you write briefs." → `authoring`.
- "Run git pull on the billing repo." → Build workflow (or user shell); project pull, not a Laima core update.
- "Add a new core role for security reviews." → `authoring`.

## Not yet run

- Step 4's `--structure` warnings on a live vault older than the document homes, and the structure repair
  in `reference.md` from manifest to applied entries, with the user agreeing, changing and dropping entries.
- Seeding set-up in the Laima/ layout.
- Step 12's one Roles proposal with its material-gap questions.
- Re-making the links to the user's own skills.
- Step 12's line on Laima's own row.
- Step 12's task-folder placement guidance.
- The tools without an adapter.
- A version read from a tool that refuses `--version`.
- The vault's repository and initial `local/.gitignore` seeded by step 3 (including leaving an existing
  `local/.gitignore` untouched and keeping `.obsidian/plugins/` unignored), and § After a core update adding
  `*.tmp` and `.*.md.*` to an existing one.
- Step 12's question on cmux's agy hooks.
- FreeHand's "Folders worked in" lookup with `FREEHAND_HOME` set and with no session files at all: empty output,
  `session.json` cwds only, no transcript reads.
- A FreeHand route in `local/Laima/setup.md` § Roles: an explicit opt-in triple taken as picked, distinct stock
  ChatGPT and custom-base routes never substituted silently, a GPT-built change not independently reviewed by a
  GPT FreeHand session, and conflicting routes asking for the whole choice.
- Step 9 by the memory folders the harness adapters now name.
- § After a core update: reconciling an existing vault after `git pull` (both with a valid `core_rev` and on an older
  vault without `core_rev`).
- Step 12 consulting `docs/model-routing.md` when proposing `setup.md` § Roles from available providers while keeping
  availability, spend and assignments local; a role's usual cell proposed as a pool of every suitable installed
  route the user allows, and § After a core update asking once about pools while keeping single-route rows.
