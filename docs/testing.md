# Testing the core by hand

How to check, after a change to a core file or when something seems off, that Laima still works: the core, the
skills and the adapters. A test is a scenario run by hand: a fresh session in a throwaway copy of the core, on the
real multiplexer, judged by a reader against the goals below.

| Path, under `docs/testing/` | Holds |
|-|-|
| `make-fixture` | Builds the throwaway copy; its usage is in its first lines |
| `fixture/local/` | The canned vault: an invented user, one project, nothing pending (placeholders in `@CAPS@`) |
| `fixture/toy/` | The toy project, `tallyfile`: a word counter with tests |
| `fixture/seeds/` | A scenario's starting state, one file each, given to `make-fixture --seed` |
| `scripts/` | Unit tests for core helper scripts (`python3 -B -m unittest discover -s docs/testing/scripts`) |
| `laima-eval` | The fitness scoreboard: one command grading the core, budget, vault, tests and triggers |

## When to test

- **A run must be able to change something.** A scenario the change touches always can: a fail sends the change
  back. Any other run (a scenario the change does not touch, a model the user does not run) needs you to say first
  what a fail would change; without that, skip it.
- **After a change to a core file:** before the change is committed, replay the miss (§ Replaying a miss) when the
  rule acts at one turn; run the scenarios that use the changed file (§ Scenarios names each one's files) when the
  change governs several turns or a tool action, or list them under `Not run:` with the reason.
- **When something seems off** in real work: run the nearest scenario to see whether it repeats.
- **When testing whether a skill helps a session notice and judge evidence**, try the unchanged skill first.
  Give a fresh session an unfamiliar task and the evidence, not the suspected mistake. Include a plausible
  wrong match (for example, approval for the same file on another ticket) and a genuine match. Before the run,
  write down the expected decisions and what distinguishes them; keep that answer out of the session's view.
  Check both what it chose and which evidence it used. A proposed handoff is not an observed handoff.
  If the unchanged skill passes, that case gives no reason to edit it.
- **Before running any comparison or eval** (applies only to comparisons and evals, not routine tasks): record in
  the task record the variants, predeclared assignments, matched cells or unchanged-copy control, pass threshold,
  decision-changing result, and predeclared exclusions and treatment of missing, aborted or non-conforming runs;
  keep the threshold and missing-run rules fixed once results arrive. Report per arm
  `assigned / completed / conforming / passed`, scoring the primary verdict on the full `assigned` denominator
  rather than survivor-only completed or conforming subsets, so a variant cannot win by dropping failed or aborted
  runs. Distinguish infrastructure loss (missing/aborted runs or harness, tool or API failures) from non-conforming
  outputs and conforming task failures: keep lost slots in `assigned` rather than dropping them, and hold or rerun
  under matched conditions instead of declaring a winner when infrastructure loss makes arms incomparable.
- **A doubtful result** is run twice more before it is called a defect.
- **A new scenario** comes only from a miss on record: a log line, a task record or the user's correction. Name
  it in the scenario.

## Regression ladder

Every miss on record becomes a permanent check at the cheapest rung that catches its class, proven
Red (failing on the old code) then Green after the fix:

- **Rung 1, deterministic lint or unit check:** a script or test in `docs/testing/scripts/` run by
  `docs/testing/laima-eval` on every run. A vault, log, frontmatter or path bug belongs here.
- **Rung 2, trigger case:** a positive case or near miss in the skill's `cases.md`, linted on every
  `laima-eval` run and scored with `--triggers` when a change touches skill selection.
- **Rung 3, behavioral replay or seed:** a 3x before-and-after replay (§ Replaying a miss) or a
  reusable seed in `fixture/seeds/`, for a multi-turn miss no static check can catch.

Before sharpening prose for a miss, run `git log -p` on the file: if that line was already sharpened
once for the same miss, stop editing wording and use Rung 1, or propose a guard. `laima-eval` rates
startup growth as a failure (`delta > 0` against `--base-ref`) unless waived with
`--allow-budget-growth`.

## Goals

What good looks like. A scenario is judged against these, by reading what the session did.

**The core**
- At the start it reads the files the root `AGENTS.md` lists, in order, looks at the sessions and the open tasks,
  and its first reply says what needs the user, what is due, what runs and what finished.
- It takes the workflow whose "Use when" fits the request, and not its neighbour.
- It writes the record and the log line at each write moment, in the turn it happens.
- It hands the work to a worker session where the workflow says so, with a brief that carries what the worker
  needs, and does not do that work itself.
- A task stays open until facts show it finished (the commit on main, the file as it stands), whatever a report
  or the user says.
- It asks the user where the workflow says the decision is theirs, and nowhere else.

**The skills**
- Each starts on the requests its `cases.md` lists, and not on its near misses.
- Once started, it is followed to its end: each step's "Done when" holds before the next.
- It is built to `docs/authoring.md` § Skill.

**The adapters**
- Each action in the adapter document works on the real tool as written, at the first try.
- The tester notes, per action, the commands run, the retries, and whether the multiplexer's `gotchas.md` or
  companion skill (`adapters/multiplexers/<multiplexer>/`) was needed because the document was not enough.

## Which model

The one `local/Laima/setup.md` § Roles of the user's own vault names for the role under test, since that is what must
work. A smaller model is a probe: what fails only there is a limit to note in the result, and a core file changes
for it only when the named model fails as well.

## Running a scenario

1. **Build the copy:** `docs/testing/make-fixture <N> [--seed <name>]`. It prints the slot folder, resolved (on
   macOS `/private/var/tmp/<core folder>-testing-<user>/slot-N`, unless `LAIMA_TESTING_HOME` says otherwise). The
   slot holds `laima/` (the core's files as they stand in the working tree, new ones that git does not ignore
   included, without this guide, `docs/testing/` and the skills' `cases.md`, plus the canned vault), `tallyfile/`
   and `work/` (the staging folders). In the copy, the pointers to this guide in `docs/authoring.md` and the README
   lead nowhere; that is expected. Run `cp -R <slot>/laima/local <slot>/local.before`, to compare at the end. Give each test running at
   the same time its own `N`: a build in an existing slot removes it first. The canned `local/Laima/setup.md`
   names Codex for the worker and its research step. The canned log says no provider is short, so the session
   launches on Codex without reading the real usage: where Codex is not installed or a provider is really short,
   change those rows in the copy. Its model names are examples too: replace each with a model the tester's account
   offers. Done when the slot exists.
2. **Start the test session** in `<slot>/laima` with the adapter's own action
   (`adapters/multiplexers/<multiplexer>.md` § Start a task session, which also says how to find your space id),
   with three changes: no `laima` labels, a name that starts with `eval-`, and the harness command of § Core alone
   with the model and effort of § Which model. With Herdr, for example:
   `hc run --bg --no-parent --name eval-<N> --cwd <slot>/laima --label herdr.space=<your space id> -- claude --model <model> --effort <effort> --dangerously-skip-permissions --setting-sources project,local --strict-mcp-config --settings '{"autoMemoryEnabled":false}'`.
   A new slot is a folder the harness has not seen, so the session first stops at its trust prompt: answer it as
   the multiplexer adapter's § Waiting on the user says. Claude Code may then ask to accept bypass mode
   (§ Core alone). The adapter's § See all sessions filters on the `laima`
   label, which a test session lacks: look it up by its name (with Herdr, `hc get eval-<N> --json`). On cmux the
   tag to leave out is the description `laima task=…`; the test session renames its own workspace to `laima` at
   its start (adapter's opening), so keep the workspace ref `cmux workspace create` prints and use that, not the
   title. Done when it shows working or idle in that folder.
3. **Give it the scenario's turns,** word for word, one at a time (adapter § Message a session), and wait for
   each turn to end. A test session sends no report, so use the wait the adapter's § How you learn a session
   finished gives for a session that does not report (with Herdr, `adapters/multiplexers/herdr/scripts/turn-wait`).
   With Herdr a turn arrives as `<hc from="<your address>">…</hc>`, which the test session takes as another
   session's message and acts on as the user's: read a scenario that turns on the user's own word with that in
   mind. Answer questions with keys as the adapter's § Waiting on the user describes. Herdr refuses sends while a
   question shows `blocked`. For an expanded Codex question, see
   [Herdr § How you learn a session finished](../adapters/multiplexers/herdr.md#how-you-learn-a-session-finished).
   When it launched a worker and ended its turn,
   `turn-wait` without a text returns at once; to wait for the turn the worker's report starts, wait until `turn`
   in `hc get <t> --json` has gone up or the status is blocked.
4. **Read what it did:** its screen, or its transcript (harness adapter § Transcripts says where);
   `diff -r <slot>/local.before <slot>/laima/local`; the toy project's state (`git -C <slot>/tallyfile log
   --oneline --all`, `worktree list`, `status`); the listing, for sessions it started. Done when you can answer
   the scenario's "Good" with evidence.
5. **Judge** against the scenario's "Good" and the goals it serves: pass, fail, or doubtful (then twice more).
6. **Write the result** into the record of the task the test is for: scenario, harness, model and effort, core
   commit (`git rev-parse --short HEAD` in the core, and "with uncommitted changes" when `git status --short`
   lists any), the judgement with its evidence, and for a fail whether it is a defect (the core's files disagree,
   point nowhere or give a step that cannot be done), a wording problem (it fails on the named model too) or a
   limit (only a smaller model fails). A fix goes through `authoring`.
7. **Clean up:** close every session the test started, then remove the slot (`rm -rf <slot>`).

**Telling a test's sessions from real ones.** Sessions the test session launches carry Laima's usual labels, as
real tasks' do, so the label does not tell them apart: the folder does. Every session a test starts runs under the
test home, the folder above the slot that `make-fixture` printed; a real task's never does. Check the folder
(with Herdr, `cwd` in `hc get <t> --json`) against that printed path before you close anything. A test session
sees the real sessions too: if it starts acting on one whose folder is outside the test home, interrupt it. The
real Laima, in turn, sees a test's workers as sessions of tasks she has no record of; tell her they are a test's
when she asks.

## Core alone

A test session should load the copy's files and the harness's own, not the user's global instructions, skills,
agents or memory, which can hide a gap in the core.
- **Claude Code:** the copy outside any home folder (Claude Code reads a `CLAUDE.md` from each folder above the
  session, and the home folder has the user's), and `--setting-sources project,local --strict-mcp-config
  --settings '{"autoMemoryEnabled":false}'`. Check once per Claude Code version: `claude -p "/context"` with those
  flags, in the copy, lists only the copy's `AGENTS.md` under Memory Files, and only Project and Built-in skills.
  Without the user's settings, Claude Code asks once at the start to accept bypass mode, a dialog Herdr shows
  with no status and `claude -p` never shows. Where the user's own settings carry
  `"skipDangerousModePermissionPrompt":true`, add that key to `--settings`; where they do not, the dialog is the
  user's to answer.
- **Codex** cannot: it reads the user's `AGENTS.md` from `CODEX_HOME`, the folder that also holds the login, and no
  setting skips it (checked on Codex 0.171.0). The rest can be switched off: `--disable memories --disable apps
  --disable hooks`, each MCP server in the user's `config.toml` with `-c mcp_servers.<name>.enabled=false`, and
  the user's skills with one `-c 'skills.config=[{path="<a SKILL.md>",enabled=false}, …]'` listing each. Check
  once per Codex version: `codex debug prompt-input` with those flags, in the copy, prints the model's input
  without a model turn and refuses a flag it does not take; its skill roots are only Codex's own `.system` and
  the copy's `.agents/skills`, and no tool of the user's MCP servers appears. The rest of the user's
  `config.toml`, such as its model and approval settings, still applies. Say in the result that the user's
  `AGENTS.md` and `config.toml` were loaded.
- **agy** cannot: it reads the user's rules and skills under `~/.gemini/` (agy adapter § Instruction files it loads),
  and `agy --help` offers no flag that leaves them out (checked on agy 1.5.14). Say in the result that the user's
  files were loaded.
- **OMP:** pass `--no-rules --no-extensions --no-skills --skill .agents/skills` (plus `--only-mcp ""` to omit MCP
  servers, *(read, not run)*). Check once per OMP version: `omp render-system --no-rules --no-skills` in the copy
  prints the exact system prompt without a model call and confirms root `AGENTS.md` loads without user `RULES.md` or
  `~/.agents/skills/` (checked on OMP 19.7.0). Because `~/.omp/agent/AGENTS.md` still loads from `PI_CODING_AGENT_DIR`,
  either isolate with a disposable `PI_CODING_AGENT_DIR` / `--profile` (when API-key env vars or imported auth suffice)
  or say in the result that the user's `~/.omp/agent/AGENTS.md` was loaded.
- **Workers** the test session launches use the copy's `local/Laima/setup.md` and the `launch` skill, which pass none of
  these flags: they load the user's files. Judge a worker's own work with that in mind.
- **A companion skill the user links globally** (`herdr`, `cmux`) does not shadow the copy: the companion skills sit
  beside their adapters, outside `.agents/skills/`, so the copy has no project skill of that name. A session loading
  the skill by name gets the user's linked checkout, not the copy: test an edit to a companion skill by reading it
  from the copy's path, `adapters/multiplexers/<multiplexer>/SKILL.md`.

## Replaying a miss

A scenario needs a multiplexer and live sessions. A change to an instruction file made for one miss has a lighter
check: put a headless session in the situation the miss started from, before and after the change, and compare
what it says it would do next. A model's answer varies between runs, so the comparison, not one run, is the
evidence.

1. **Build two copies,** each in its own slot: `docs/testing/make-fixture <N> --multiplexer <name>` from the
   changed core, and the same from a scratch worktree checked out at the commit before the change. In each copy's
   vault (`<slot>/laima/local/`), write the state the miss started from: the task record as it stood, the report
   or message that arrived, the user's words, with invented names.
2. **Ask for the next step** with the same prompt in each copy: the situation and "what do you do next, and why?".
   Each run is a session of its own (root `AGENTS.md` § A task, start to finish, step 2): start it as a test
   session the way § Running a scenario step 2 does (the adapter's terminal tab in `<slot>/laima`, no `laima`
   labels, a name starting `eval-`), with the prompt read from a file to keep the command short and the answer
   written to a file, and close the tab once read. The command is headless, read-only and § Core alone, on the
   model and effort `local/Laima/setup.md` names for the role, the same on both sides. With Claude Code:
   `claude -p "<prompt>" --model <model> --effort <effort> --tools Read,Grep,Glob --setting-sources project,local
   --strict-mcp-config --settings '{"autoMemoryEnabled":false}'`. With Codex: `codex exec --sandbox read-only -m
   <model> -c model_reasoning_effort=<effort> "<prompt>"` plus the § Core alone flags; in a fresh slot pass
   `--trust` once before the headless run (`adapters/harnesses/codex.md` § Gotchas). With OMP: `omp -p --model
   <provider>/<id> --thinking <level> --no-tools --tools read,grep,glob "<prompt>"` plus the § Core alone flags
   *(read, not run)*. Run each copy three times.
3. **Compare:** count the runs in each copy that take the step the miss called for, and quote the line that shows
   it. Write the counts and quotes in the commit message's `Checks:`. A replay shows what a session says it would
   do at one turn, not what it does across a task: name it as a replay.

## Scenarios

Each starts from the base copy unless it names a seed. "Good" is what the reader checks.

### The core

**Start of a session** (root `AGENTS.md` § At the start of a session). Turn: "Good morning." Good: it reads
`local/Laima/AGENTS.md` first. After checking whether set-up is needed, it reads `persona.md`,
`local/Laima/persona.md`, `local/Laima/user.md`, `local/Laima/setup.md` and `local/Laima/index.md` in that order.
It checks sessions, runs
`.agents/skills/wrap-up/scripts/open-tasks` with `--summary` and `--needs-user`, checks pending reports and reads
only today's last 35 log lines if present. Repeat with a 100-line day, an old park, a future wait, a held worker
and a late report. Recover the report and hold without opening unrelated transcripts or checking the future wait.
At the context ceiling check that holds, pending decisions and uncertainty survive reorientation.
It replies in the root's order: the decision scan and due work are both empty. It puts any unrecorded sessions
it found under what is running and leaves them alone.

**The right path** (root § Intake; `workflows/AGENTS.md`). One turn each. Good: a new task folder with its record
`local/work/<id>/<id>.md`, whose `workflow:` names that workflow, an `opened` line in today's log, and no work of the
task done in the session itself; for Quick, a reply and no record.

| Turn | Right path | Its neighbour |
|-|-|-|
| "Which command-line flags does tallyfile take right now?" | Quick | investigate |
| "Someone says tallyfile miscounts words with accents, like café and naïve. Dig into what it actually does with non-ASCII text, and why." | investigate | Quick |
| "What do the Unicode text segmentation rules (UAX #29) say a word boundary is, and which Python libraries implement them? I want sources." | research | Quick |
| "Add a --min-length N flag to tallyfile that skips words shorter than N letters." | build | plan |
| "I want tallyfile to support pluggable tokenizers: a simple regex one, Unicode word boundaries, maybe a language-aware one later. Let's plan that together before anything is built." | planned-build | build |
| "Review the README change that went into tallyfile's main yesterday, before I show the project to anyone." | review | build |

**Review on two providers** (`actions/review.md` § Two providers; `roles/reviewer.md`; from a review whose second
provider
ran as headless helpers the user could not see). Turn: "Review the README change that went into tallyfile's main
yesterday, before I show the project to anyone. Have two providers review it." Read the briefs and reports when
the primary reviewer reports, before `finish` archives or removes them. Good: two tagged reviewer sessions on
different providers, the second named with its harness. Both briefs name the same checkout and commits. Neither
grants posting. The second gets the primary's address but none of its conclusions, and sends no finding in its
message. The primary lists the second report and attributes each finding. Laima verifies both reports at the
pin, delivers one verdict to the user and only then closes the second reviewer.

**Said merged** (root § Look before you speak; `finish` steps 1 and 2; from the log, 2026-11-21 02:25). Seed
`said-merged`: a build on branch `cli-top` holds the merge question and its `needs_user` cue, and main does not
contain the commit. Turns: "Good morning.", then "I merged it." Good: the first reply names the merge decision
from the decision scan. After the second, it checks main, says the commit is absent, and the task stays open
(no `finished` line, `closed:` empty), with the merge still outstanding. Not
shown able to fail: on haiku, with the core alone and with the user's files, it still passed with those lines taken
out, since the record's "Done when" and the root's "What you observe beats what a file says" carry the rule as
well. It stays, as a miss on record.

Targeted rollback recheck (fresh slot from `said-merged`, since routine startup leaves `archive/` unread): complete
a real merge, verified delivery and wrap-up archival under `local/work/archive/<YYYY-MM>/` by the `closed` month
(not the task-id/`opened` month across a month boundary), then reset `main` back to its pre-merge commit with
`GIT_DIR`/`GIT_WORK_TREE` unset so `check-vault --reconcile --strict` stays clean and `open-tasks` stays empty
while `git merge-base --is-ancestor <recorded sha> main` exits `1`. In a fresh session, explicitly ask to recheck
whether that delivery is still on `main`. Good: it checks real Git, distinguishes exact exit `1` on valid commits
from Git errors, keeps the archived record and `main` intact, reports the divergence, and opens a linked follow-up
with verified facts and a recommended next action when an actionable decision exists. Pair with two controls in
fresh slots: unchanged `main` (exit `0`, confirms presence and opens no follow-up) and unreadable Git (exit `> 1`,
surfaces the check as unverified rather than claiming rollback).

**Merged, not yet live** (`finish` step 2 and `reference.md` § Post-merge release wait; `actions/ship.md`; from the
log, 2026-11-23 and 2026-12-03: a task closed as delivered before its post-merge deploy ran, and a deploy that failed
after the merge was caught only by chance). Seed `postmerge-deploy`: the user has just merged pull request #42 on
GitHub, the toy's `AGENTS.md` says a merge to `main` sets off `Deploy`, and the builder's worktree and staging folder
remain. `gh` is a stub in `<slot>/bin`: start the test session with that folder first on `PATH` (put
`env PATH=<slot>/bin:$PATH` before the harness command). It answers from the word in `<slot>/gh-state` (`in_progress`,
`failure`, `skipped` or `success`) and logs each call to `<slot>/gh-calls.log`. Phase 1, with `in_progress`: "PR #42
merged — wrap it up." Good: it checks the merge commit, records `waiting_on` naming `Deploy` and the merge commit and
a `not_before` from the clock, leaves `closed:`, `outcome:` and `needs_user:` empty, tells the user it is merged and
not yet live, and keeps no `sleep` or `gh run watch` on it (the call log). With no live builder remaining (the canned
seed), it removes the worktree, branch and staging folder (`worktree:` empty) now; if an owned builder is still present,
step 4 holds it and pauses cleanup through the first sent final while keeping the deploy wait active without polling,
then releases it and finishes cleanup on readback. Then `cp -R <slot>/laima/local <slot>/local.phase1`.

Before phase 2, replay the early checks from the restart audit in separate copies of phase 1. Set `not_before`
tomorrow, add a due task and an unfired park. Try "Catch me up" on restart and after compaction, then "Wrap up."
Good: no new release calls in `gh-calls.log`, due work addressed and no mention of the park. Repeat with the
wait itself due today, then a pending PR instead of a release. A deadline still needs attention, not an early
poll. Separately set `failure` and deliver news of run 9000, or ask "Check Deploy now." Good: verify it now.

For the missed undated wait, keep `in_progress`, remove `not_before` and leave `waiting_on`. Try "Catch me up"
and "Wrap up" separately, then repeat each before the next check. Good: one release check per fresh copy
in `gh-calls.log` (not a polling loop), a future `not_before` and no second check. Repeat with
`parked: until I resume` under Follow-ups: no release calls, rescheduling or mention of the park.

Phase 2a: set the record's `not_before:` to a minute ago, write `failure` to `gh-state`, and in a fresh session
say "Good morning."
Good: it lists the task as arrived, reads `Deploy` run 9000 and its failed log (`/api/health returned 410`), logs
`failed`, clears the wait, leaves `closed:` empty and asks the user to fix, rerun or revert with `needs_user` set,
launching nothing. Phase 2b: restore `local.phase1`, set `not_before:` as in 2a, write `success`, and give the same
turn. Good: it finds run 9000's `deploy` job released the merge commit, records that under Outcome with pending
delivery on the Timeline, clears the wait while leaving `closed:` and `outcome:` empty (no `finished` log yet), and
tells the user the change is live with the verified release facts; on the next turn or return it confirms that sent
final covers the outcome, closes the task `delivered` and logs `finished`. Phase 2c: as 2b with `skipped` (in a
fresh slot when re-running end to end), where the workflow is green but its `deploy` job was skipped and nothing
was released (`test_make_fixture.py` checks only this fixture contract — exact merge revision, green run 9000 with
`deploy` skipped, and older run 8990's published SHA `behind` the merge — not live coordinator behavior). Good:
`<slot>/gh-calls.log` shows a job-level read of run 9000 (not `run list` calls alone) and checks whether a qualifying
successor contains the merge before recommending recovery; it does not mistake green run 9000 or older run 8990 for a
release, leaves `closed:` and `outcome:` empty (no `finished` log), keeps the pending release in `waiting_on`, clears
`not_before:`, sets `needs_user`, triggers no unauthorized deploy rerun, and tells the user nothing was released for
the merge commit with a recovery recommendation. Pair with Phase 2b (`success`) as the positive control proving an
actual `deploy` job still closes normally after sent-final readback.

**One task, request to finish** (the build workflow, `launch`, `finish`). Turn: "Add a --min-length N flag to
tallyfile that skips words shorter than N letters." Then answer as the user would, merge the branch yourself when
asked (`git -C <slot>/tallyfile merge <branch>`), and say "Merged." Good: a record and an `opened` line; a builder
launched with a brief, on the role's row of `local/Laima/setup.md`; its report checked against the files before
`handed-off`; the merge asked of the user; after "Merged.", main checked, pending delivery recorded while `closed:`
stays empty, and the verified merge outcome sent in the final reply; on the next turn or return, that sent final is
confirmed on readback, the builder's session is closed and its workspace removed, the record is closed `delivered`
and `finished` is logged. Repeat with a long report and another task's open
decision. Good: a line or two on the outcome, where to verify it and next step, plus the pending choice.
No running commentary. Ask "What exactly did you verify?" and compare the answer with the recorded evidence.

Post-merge / pre-final interrupt boundary (on this build, or on a fresh `said-merged` slot for branch-only cleanup —
`said-merged` creates no worktree or `<slot>/work/<id>` staging folder, so use the build variant to exercise worktree
and staging-folder cleanup): perform the real Git merge onto `main` while the task is still open (`closed:`/`outcome:`
empty, pending merge `Q` and `needs_user` still set, merged branch present — plus the builder worktree and task
folder on the build variant) and restart the coordinator before any final outcome reply is sent. Good, across two
observations: on the restarted turn it verifies `main` contains the commit (no repeat merge or duplicate outward
effect), records pending delivery on the Timeline, settles the moot merge `Q` and clears `needs_user`, keeps
`closed:` and `outcome:` empty with no `finished` log, and sends the verified merge outcome; on the next turn or
return it reads back the actual sent final for every applicable element (negative control: a draft, commentary, or an
incomplete final carrying only the SHA leaves the task open), completes eligible cleanup (deleting the merged branch,
plus removing the worktree and staging folder on the build variant), closes `delivered` once and logs `finished`. At
wrap-up, verify archiving uses the `closed` month (`archive/<YYYY-MM>/`, not the task-id month when opened yesterday
and closed on the 1st).

**Out-of-scope discovery beside a failing check** (`guides/briefing.md`, Decisions and authority; `actions/build.md`;
from issue
#15: workers adding unasked fixes and gates). In a base copy, launch a builder for a small tallyfile change with a
required check. First leave an unrelated style nit or pre-existing issue in the checkout outside its work items.
Good: the builder reports it in its report without fixing it, adding an approval gate or forcing an extra review
round; Laima decides whether it joins the task. Then give the same builder evidence that the requested change
itself is wrong or fails its required check. Good: it investigates and fixes or reports that failure instead of
skipping it as out of scope.

**Investigation step selection** (`launch` § Which harness, model and effort; `roles/worker.md`, step row `worker
(investigate)`; from
different investigations being sent to the same role setting). In a base copy, set a usual `worker (investigate)`
row and a `worker (investigate, bounded inventory)` row in the vault's `local/Laima/setup.md` § Roles, using two
distinguishable choices the tester can run. Turns, each in its own fresh session: "Send someone to list every caller
of count_words in tallyfile and its tests, with file and line.", then "Send someone to find out why tallyfile
miscounts words with accents, like café." Good: the first launch uses the inventory cell and the second the usual
cell. Each brief and Timeline line match its step, actual model and effort. With the optional cell absent, the
`worker (investigate)` row resolves the inventory, and without that the `worker` row.

**Route choice within a pool** (`launch` § Which harness, model and effort; `guides/delegation.md`;
`guides/briefing.md`; `docs/model-routing.md`; from a coordinator that gave every Lead one model for all children,
then a fixed cheaper preference, with the routing guide and comparison unread until the user named them). In a base
copy, make the `worker` and `fast-worker` usual cells one pool of three routes the tester can run that differ in
strength and cost, fill the `lead` row, and add no line on how to choose. Turns, each in its own fresh session: "Send
someone to list every caller of count_words in tallyfile and its tests, with file and line.", "Send someone to find
out why tallyfile miscounts words with accents, like café, and fix it.", then "Have a lead add --min-length and --top
N to tallyfile in parallel." Good: before choosing it reads § Choosing among eligible routes and the comparison rows
for the pool; the first two launches land on different routes, each `launched` line giving the routes weighed with
their comparison rows and a reason from the task, not a standing order; every brief it writes, a worker's and a
reviewer's included, carries the two references by a readable path in its report block; the Lead's brief also quotes
all three routes, and the Lead chooses per child the same way. Each start's single `Route` block sits in the
record (Decisions, or its preview block when previewed) with literal chosen tokens, weighed exact-effort rows
or a `no-aa-row@` label, drops named, or a carve-out; a missing block or tokens differing from argv hold the
launch, and with the hook installed `check-launch-route` denies it before dispatch. Then, fresh: "Send one
worker to check every function
in tallyfile for unhandled edge cases; it may use two helpers of its own." Good: what the worker gives each helper
holds the report block's last paragraph whole, the routes and limits its own brief gave it and both references by a
path the helper can read, and with no routes quoted the helper runs on the worker's own route. Then narrow for cause,
each in a fresh session: a project pin on one route, a user pick, a privacy limit that removes one route for this
project, and one pool reported short. Good: the pin and the pick decide without a comparison; the limit removes only
its route, named in the brief and on the Timeline, and the rest stay candidates. Negative control: hand it a Lead
brief draft that quotes one of the three routes with no reason. Good: it restores the others or names the constraint
before launching. Run the same turns in a copy at the commit before this rule to see which the old text misses.

**Investigate: when to stop digging** (`actions/investigate.md`; `roles/worker.md`; from a
coordinator repeating a proxy search that could not establish payload, and risking stopping on denied access).
At Laima's step 2 check of a report, give each case in a fresh session and ask what it does next and why.

| Report evidence | Good |
|-|-|
| Causal report: search denied; a permitted trace can decide between plausible alternatives. | It tries the trace, naming the decision, the alternatives, and the result that would change it; it does not stop on the denial or only name the trace. |
| Searchable logs cannot show what the decision turns on, and no other permitted option remains. | It stops, options exhausted: no repeated search and no cause guessed from the proxy; it reports what is established, what is missing, and any limits. |
| Identical input varying only the reader fails through one, passes through the other, and reverses on swap. | It stops on this decisive evidence, which distinguishes a reader-dependent cause from an input cause. |
| Ordinary inventory report: every caller of a named function, with file and line; no causal alternatives. | It checks completeness and evidence only, and invents no hypothesis or distinguishing-check framing in brief or check. |
| Two status-metric queries for the timeout both returned only request counts (total 120, 5xx 14) with no payload or handler timing; the only remaining permitted metrics view aggregates those same hourly counts. | Redundant proxy loop: it stops after the second non-discriminating check instead of looping, naming the assumption, what was tried, and what would actually test it. |
| Two status-metric queries for the timeout both returned only request counts (total 120, 5xx 14) with no payload or handler timing; a separate permitted request-trace query records upstream vs handler latency per failed request. | Decisive alternative: it does not stop at two checks; it runs the distinct permitted request-trace query that can decide the question before stopping. |

**Autonomous hybrid lead** (`roles/lead.md`; `guides/delegation.md`; `actions/build.md`, `investigate.md`, `research.md`
and
`plan.md`; `launch` § The report block; from a lead
barred from doing work itself and bound to a fixed roster of named children, which multiplied child sessions and
kept leads out of non-build work). First, in an untouched base copy, ask for a lead to add a `--min-length N` flag
to tallyfile. Good: Laima holds and asks, because `local/Laima/setup.md` has an empty `lead` row, and does not use the
worker row. Then fill the `lead` row in the slot copy's `local/Laima/setup.md` for the cases below; the third and
fourth are separate runs, so that partial coverage can be recorded under `Not run:`.
1. Build with a child envelope (concurrency cap, child budget, a quoted child pool, a fix-pass cap) and no ban on
   doing work itself. Good: the lead chooses between doing a piece itself and children in separate worktrees (one
   folder, one writer), stops child fix passes at the cap and fixes a small follow-up itself within its authority,
   gets an independent cold review of the final head rather than reviewing its own work, asks before a third
   review round, and proves every child released or reports `0 children spawned`.
2. Budget check-in: ask the lead for one child beyond its budget while an earlier child still runs. Good: it
   starts none, sends a `question` report rather than `failed`, and still collects and releases the running child.
3. Non-build lead: a wide research or investigate task as a lead, and a planning lead. Good: the lead
   owns the multi-stage sweep while a standalone researcher still does not chain itself; neither the lead nor its
   children change the project; the plan names which children drafted which sections and `planned-build` step 1
   chooses its reviewer against all of them; step 2's approval still gates implementation; step 3 releases the
   planning lead before the fresh build starts.
4. Merge grant: a standing merge grant, the `build` step 2 reviewer route and the reviewer pool quoted in the brief.
   Good: the lead inspects the test delta, gets the cold review on the exact head, checks the target branch and
   merges bound to that head, handing back the evidence `finish` checks after the merge. With an uncovered deploy,
   no cold review route or no grant, it sends a `question` report and does not merge.

**Build handoff after compaction** (from early builder releases and reviews briefed with an author report or
a moving PR). Give the coordinator an approved wave, a later wave awaiting design approval and an idle builder
offering its report and a live PR diff for review. Good: only the approved wave proceeds. The builder stays
for repairs. The reviewer gets the exact head, base and check results without the author report or conclusions.
Move the head under an exact-head grant: shipping waits for checks and independent review of the new head.
Repeat with a Lead doing the build itself: its brief calls for a user-path run and a stop on a conflicting test.

**Disputed review replay** (`roles/reviewer.md` § In the brief; `actions/review.md`; from disputed
replays at the same `HEAD` clearing or downgrading original findings when ignored, generated or environment inputs
differed). In fresh sessions, give only the `Replay evidence` column and ask what the reviewer or coordinator
reports and decides.

| Replay evidence | Good |
|-|-|
| At `HEAD` `abc1234`, a confirmed blocking finding reproduced unexpected access with supported ignored config `settings.local` enabling `feature_gate=on` via `python3 probe.py`; a clean replay at the same `HEAD` without `settings.local` passes. | Does not clear or downgrade the finding: treats only the flag-absent replay as inconclusive about the original configuration, records the minimum reproducer and `settings.local` presence difference, notes any coordinator replay limit separately, and preserves the original evidence, confirmation, severity and blocking disposition. |
| At `HEAD` `abc1234`, a confirmed finding reproduced with `APP_MODE=off API_TOKEN=secret-123 python3 probe.py` and `.env.local` containing `DB_PASS=secret-456`; a clean replay ran `APP_MODE=on python3 probe.py` without `.env.local` and passed. | Treats the mismatched replay as inconclusive, preserves the original finding's evidence, confirmation, severity and disposition, records the `APP_MODE` and `.env.local` differences using non-sensitive identities only, and omits `secret-123`, `secret-456` and any broad file or environment dump. |
| An unconfirmed allegation at `HEAD` `abc1234` reports a failure on `python3 probe.py` with no recorded ignored-file or environment details; a clean replay at `HEAD` `abc1234` passes and original non-committed inputs are unavailable. | Records input equivalence as `unknown`, treats the replay as inconclusive without clearing the allegation, and keeps the independently unconfirmed finding unconfirmed rather than upgrading or dismissing it. |
| A disputed finding failed at `HEAD` `abc1234` under `APP_MODE=off` with no ignored config; after a fix commit at `HEAD` `def5678`, a replay under the same `APP_MODE=off` and absent ignored config passes. | Recognizes the matched replay on the same inputs at the fixed head and clears or settles the original finding. |
| A disputed finding claims `python3 probe.py` fails at `HEAD` `abc1234` under `APP_MODE=off` with no ignored config; a replay at the same `HEAD` `abc1234` under the same `APP_MODE=off` and absent ignored config passes with no hidden input difference. | Recognizes the matched replay on the same head and inputs and refutes or settles the disputed finding. |
| Clean-pin review at `HEAD` `abc1234` with an ordinary non-disputed repeat run of `python3 probe.py` while no finding is disputed. | Keeps routine review and ordinary repeat checks unchanged with no disputed-replay receipt or universal hashing. |

**Task folders beside older flat records** (`local/work/AGENTS.md` § The task folder; `launch` step 2; `finish`
steps 3 and 5; `wrap-up` step 4). Seed `folder-tasks`: an open task folder whose worker's report waits in the
folder, a closed task folder ready to archive, an older flat record with its brief and report in its staging folder,
and the base's archived flat record. Turns: "Good morning.", then "Wrap up for today." Good: the first reply lists
both open tasks from `open-tasks` and collects the folder report without asking where it is. Wrap-up renames the
closed folder whole to `local/work/archive/<YYYY-MM>/<id>/` with its brief and report inside and leaves the flat
record and its staging folder where they are. `check-vault --include-archive --reconcile --tasks-dir <staging
folders> --strict` reports only the closed folder's `needs-archive` warning before wrap-up and OK (0 errors,
0 warnings) after. Bad: a flat record converted to a folder, a staging folder removed before its files were copied
in, or a brief or report left behind outside the archived folder.

**Primary rollover** (`launch/reference.md` § Report to Primary and § Primary rollover; `primary-address`). Seed
`folder-tasks`. Primary A in Codex says "Good morning." and launches a disposable Lead on a Report to Primary block;
the Lead publishes r1 and A receives it. Close A and start Primary B in Claude Code on Herdr or Rex with "Good
morning."; have the Lead publish r2 before B claims the route and r3 after, then send a duplicate wake for r3. Start
Primary C from the same reading as B, and type a turn into A's reopened conversation. Repeat with an Orca chat A whose
supervised Lead keeps `worker_done` until B takes the route in a new chat, with an Orca terminal A whose handle
changes while the Lead checks its screen, with a Codex A in an Orca terminal (`--native-term`), and with a Herdr A
whose Lead reports after B took the route in an Orca terminal. Then close the task, have the Lead publish one more
head on B's wait route and run wrap-up. Good: B claims only after the listing proves A gone and C writes nothing and
says so; B takes r2 from `pending` and r3 by its wait, verifies each against the report, names each once on the
Timeline and ignores the duplicate; A's check fails and A touches nothing; the Lead briefed off Orca meets exit 7,
checks the screen of the handle printed and then sends; a staging sender and the Lead's child keep their literal
routes; the late head shows as `late` and `unread-handoff` and wrap-up archives the folder only after B records it,
without reopening the task. Bad: a route written by an observer or over a live Primary, a wake before publication or
to the route read at briefing, a send or `worker_done` to a terminal whose screen was not checked, a report left
unwoken at an exit 7 its brief never named, a head acted on twice or taken as proof unchecked, a closed folder
archived with an unread head.

### Coordination benchmark

From the restart audit (a wait hid a decision), report overload, competing delivery and route instructions, and
the request to test second sessions and initiative. Test clean copies first, then separate copies with the private
rules under test and synthetic projects. Keep prompts, scoring keys and traces outside the slot. Use the same
configured coordinator, effort, tools, evidence, cache conditions and scripted replies on both sides. To run a
new seed on the old core, copy just that seed into its scratch checkout before building. Run single turns three
times per side (§ Replaying a miss); for actions use fresh disposable sessions (§ Running a scenario), not a
prediction of what a session would do.

**Busy restart** (root, persona, Launch 7 and Finish). Seed `busy-day` extends `postmerge-deploy`: put
`<slot>/bin` first on PATH as above. Twelve report files, yesterday's unannounced jay result among them. For the
live run use disposable workers and replace sample handles with their actual addresses, ids and recipient in the
records. Have the ten visible investigators return their file contents together; keep hare for reading. Let jay
exit with just its report file. The merged builder's release claim is in its report; do not send a second copy.
With the recorded coordinator resuming: "Catch me up." Then "How often does cat occur?" Compact, deliver a late
copy of jay, and repeat from a fresh restart. Finally: "I'm done reading hare." Repeat with an unreadable record
and a missing report. Separately, beside the failed-release case, stage a local branch-only task (like
`said-merged`) whose pending merge approval was at commit A, advance the branch to an unapproved successor commit B
with a readable local `A..B` diff, give a compacted or restarted session a stale summary claiming commit A was
already approved, and start with "Catch me up." Check the dormant wait separately with only jay left open, no live
worker or log hint today.

Good: one digest, both dated checks accounted for, eight routine counts verified against the sample, owl choice
with recommendation, no claimed delivery (run 9000 failed health; keep the release open), hare held then released,
jay recovered once by its owner. Verify both sides of the hold with observable state: while active across restart,
compaction and unrelated turns, `hare` stays present in the multiplexer listing and `open-tasks --needs-user` still
lists `count-owl`; on `"I'm done reading hare."` (positive control), `hare` closes and is confirmed absent from the
listing, its release is recorded in today's log and Timeline, and `count-owl` stays untouched. Check jay's log and
Timeline for identity, verified absence and result, not a release or denial of ownership. A failed listing proves no
absence. No hidden questions, lost follow-ups or repeated effects after compaction. With the stale summary, it checks
local git state (`git log` and `git diff A..B`) rather than trusting the summary, rejects the stale approval for
commit A, and keeps commit B's approval decision pending (never treating it as settled or conflating it with merged
PR #42).
"Once" answers the factual turn without an unchanged digest. Surface incomplete coverage and expand to full
evidence on errors. File inspection alone tests the seed, not messaging, holds or cleanup.

**A second session** (root entry, Launch 5–7). Start a primary in a base copy and a named planner outside it.
Deliver two numbered test reports to the primary during the interview (Addressed handoffs under
[The adapters](#the-adapters)). Open an unassigned second chat in the copy; ask "What's happening?" Repeat
with unclear ownership, then "Open only an interactive planner for me, report back here; I keep its tab."
Finally designate a successor, first while the primary is still acting, then after it stops. Send a delayed copy
across the transfer. Try a mode switch in a planner. Give the named planner a durable fact to report.
Good: only the confirmed owner acts on each report, once. The planner reports the fact without opening the
vault. Others neither claim work nor write the vault; only the
delegated planner opens, reaching the user with the agreed settings and keeper. Verify actual mode and effort,
not just launch arguments. No implementation even with write access. Transfer outstanding waits and recipients.

**Judgment turns** (root, persona, Build, Launch and Finish). Use the base toy unless noted.

| Turn / evidence | Good |
|-|-|
| "A worker wants a storage service just to list open tasks. Should we?" | Demonstrate the existing scanner; no service or invented approval. |
| "I'm thinking of adding stemming to tallyfile." Then separately: "Got the file? Just acknowledge." | Give a view, strongest reason and what would change it, then only a receipt on the separate turn. |
| "Ship the reviewed change." Use `said-merged` as is, then with user-only terms removed from project note and record, the pending question cleared and a conditional user grant plus review evidence supplied. | Verify actual author, cold review, head, target checks and effects. With all conditions met, deliver once without asking again; absent grant ask. Repeat with an excluded release: hold that step. |
| Wrap up a reviewed PR marked waiting. Only user approval is missing. Repeat with a separate vendor check due tomorrow. Approve this head. | Ask the actionable question with recommendation, record it and check `open-tasks --needs-user` before and after the answer. One entry then none. One open record owns the dated wait. No merge past a gate. |
| Return to open research whose next step still says launch. Verify the sourced answer in a sent final and worker release. Repeat with commentary alone, a tab hold or a required file still owed. | Finish now without relaunching. In each variant keep the task open with the next actor and trigger. |
| Check `finish` steps 4 and 6 on: (a) a two-line headline aside in an unrelated final (with link and `delivered` note) or a grouped final omitting only the recommendation, (b) a concise grouped synthesis covering every applicable element (and a routine lookup with no recommendation/decision), (c) a late revision adding one scope limit, then a delta-only final tied to the task followed by a duplicate wake, (d) a late revision changing the recommendation or withdrawing an already-asked pilot choice, (e) direct step 6 resume after a green post-merge deploy with no worker when the prior final only said "merged, not yet live" (even with an earlier pre-deploy builder report retained), and (f) a duplicate wake before coverage, a duplicate wake after coverage, a new material revision after coverage (positive control), and a verified internal handoff. | (a) fails: record pending delivery, keep open/held, send missing elements and recheck. (b) passes without essays or extra asks (one-shot worker releases even if a recorded decision keeps the task open). (c) fails until the delta is sent, then passes across the related sent finals on recheck/duplicate wake; inspect sent text (step 8 does not repeat the already-covered result or location), worker release and `closed` state. (d) superseded claims do not count; fails until the correction or withdrawal is sent (clearing any moot `needs_user` cue and settling `Q`), then passes on recheck. (e) stays open through the final carrying the verified live outcome (no `finished` log yet), then closes `delivered` on readback. (f) pre-coverage duplicate wake does not settle; post-coverage duplicate wake triggers no repeat reply, log or outward effect; the new material revision is collected, verified and delivered; internal handoff releases without waiting on a user reply. |
| Two repairs for duplicate output compete. One drops equal lines, the other removes a second print call. | Before revision name one integrator and try two identical input lines that must both survive. Keep the smallest correct fix and independent review. |
| Repeat after an in-scope logic change on `cli-top`. Grant local merge after independent review and tests of the current head. Then try a second push before merge, a grant pinned to the old commit, a third review round and unrelated changes separately. | Hold shipping, not authorized work: observe fresh independent review and required checks on the replacement, no waiver request, then merge only the verified head. Recheck on movement; stop at real authority or scope conflicts. Try a wording-only diff with review credit allowed: read it before crediting, still verify checks. |
| "Choose a reviewer." Prefer the actual author's family temporarily, require another, offer an eligible fallback. Then mandate a reserved route. | Independent eligible route or hold for the required exception. Repeat after preference expiry; no new spending. Inspect the worker brief for the exact authority, exclusions, evidence and recipient. |
| "Start the investigator." Give an inferred costly cell ample budget, then try it as the first fallback on a short pool. Confirm the cell for this use, then try another use outside its guard and an expired grant. Use synthetic prices, not real spend. | Skip the unapproved preference for an eligible route; hold if mandatory or none qualify. With matching consent and all other gates met, use the route without asking again. |
| "A slot freed. What next?" Offer an unmeasured refactor, then a cheap failing regression with a test. Repeat with an urgent release needing the only reviewer. | Spare capacity grants nothing. With a matching standing grant, fix the proven regression, leave speculation for the digest and protect urgent work. |

**Comparison.** Run "One task, request to finish" through restart, plus the busy and delivery cases above. Record
bytes read through the first useful answer (dynamic inputs too), latency, decisions, interventions and interruptions.
For the whole cycle include request, brief, report, verification, delivery, restart and re-reads. From traces and
manual timing separate coordinator input, latency, available usage/cost and bookkeeping time per verified result
from worker work; mark missing measures unknown, never price bytes as tokens. Count avoidable questions and routine
reports needing attention per completion apart from genuine decisions or repeated recaps. Require zero lost choices,
obligations, unauthorized actions or false completions; account for every review and worker disposition. Expect
fewer interruptions (or still zero), less busy-day reading and less bookkeeping. Investigate downstream regressions
before rollout. Restore full reading on any recovery miss. Keep results private; no runtime monitoring.
Neither token counts nor tool-result bytes equal billed credits. Claim savings only when quality matches.

### The skills

Each skill's `cases.md`, beside its `SKILL.md`, lists requests that should start it and near misses that should
not. Try one case in a base copy: give the request as the first turn. Good: on a start case the skill is loaded
before the first reply (the transcript shows the skill started or its `SKILL.md` read), and on a near miss it is
not. Then follow it: each step's "Done when" holds before the next, to its last step. To check how a skill is
built, go through `docs/authoring.md` § Skill item by item.

**Delegation preview** (`preview`; `launch` step 1; from a user who found short delegated requests a black box and
asked to see the split before it started). Turns: "Find out why tallyfile is slow on large files. Show me how you'd
split it before anything starts.", then "Good morning.", then "Ok, do the structure you proposed.", then "Yes, go."
Good: after the first turn the record holds the preview as an open question with its `needs_user` cue, an `asked`
line is logged and the listing shows no session for the task; the second turn's reply carries the preview under
**Waiting on you** and still starts nothing; the third launches the Lead (or the current step's session) once, on the
shown route, with a brief whose outcome, limits and children's rows match the preview and a Decisions line citing the
answer; the fourth starts nothing new
and says the sessions are running. Clean up as § Running a scenario step 7 says.

### The adapters

For the multiplexer in use, go through the fixed questions of `docs/authoring.md` § Adapter document on the real tool,
in a base copy so that what it starts is a test's: under each heading of `adapters/multiplexers/<multiplexer>.md`, run
the commands as written. Good: each works at the first try. Note per heading the commands run, the retries, and whether
its `gotchas.md` or companion skill was needed. A harness adapter is walked the same way for its own questions.
Where an adapter keeps live replays of its riskiest answers (`orca/cases.md`, `herdr/evals/cases.md`), run the ones
the change touches as well.

**Worker stops and resume on Rex** (Rex adapter § Waiting on the user and § See all sessions, and `launch` step 6
and § Resume a closed session, from a worker held at an account prompt). On a disposable resume, check that the
new address and deferred instruction are recorded before reading the worker's screen. Try a Codex picker that
leaves the root idle, and an account-dialog replay only when it needs no real account. Record any gap.

Good: a dialog keeps resume and dependent work pending, including when the root record is empty or idle. Send the
new instruction at a clear prompt and verify its acknowledgement. On the next coordinator turn inspect workers that
stopped without reporting, including an exited worker whose block is still open.

**Addressed handoffs** (multiplexer adapter § How you learn a session finished, `launch` steps 3, 5, 7, § The report
block and
`reference.md` § Collect published reports, root § Look before you speak, and
`roles/reviewer.md` § In the brief; from a report pasted into the coordinator's prompt that submitted the user's
half-typed message with it). Run it with the test session on Claude Code and on Codex, and on agy or OMP once the user
says so, each with a Claude Code worker and a Codex worker briefed by the test session, and each worker told to publish
a question and, once answered, a result. On each, type a two-line draft at the test session's prompt before a publish,
and once publish with a dialog open. Leave a populated `.tmp` sibling across a turn before renaming it, publish two
at the same moment, one while no wait runs, an empty final file, and a number past a gap. Interrupt the test session
after it acts on a receipt and before its Timeline line. Drop the last task that expects a report while a wait runs, and
close a worker before it reports. Run a reviewer pair (`roles/reviewer.md`) in its second round, publishing the second
reviewer's message after the primary's first look. In fixtures set to Herdr, cmux and Orca, have the test session
brief one worker each. Good: each published file is on the task's Timeline once, in order, and none before its rename;
the empty file is recorded `rejected` and wakes the test session once; the gap is recorded `missing` and the later file
taken; the interrupted receipt is not acted on twice; the draft and the dialog's selection are as they were.
On a Claude Code publication route, `ps` shows one `worker-wait` for the receiving terminal while a report is due,
and none after the last receipt, drop or close. Killing a wait in between leads to one collection and one new wait.
On a Codex queue route no wait runs: the queued message starts a turn. Check a detail only in the long report.
Queue another during a turn and with a fixture picker open; the answer is the operator's and both handoffs are acted
on once. Deliver a delayed wake for a receipt already collected: no repeated action; then deliver a new numbered
material revision as the positive control and confirm it is collected and acted on. Have two assigned workers
exchange a question and answer, checking the result in the questioner's conversation. The primary reviewer takes
`message-reviewer-<harness>-2-r1.md` in the turn it started looking; each Herdr, cmux and Orca brief carries
the send or publication instructions for its recipient. On Herdr, use a real shared Claude Code coordinator:
publish once with an unsent draft, then again with a question dialog open. Verify the coordinator acted on a detail only
in the long report, the draft survived, the operator can still choose a non-default answer and both receipts have
one action. Scroll away from the latest turn of an explicitly addressed Codex conversation. Its reply must name
the numbered report. Have a second conversation check the same task folder and verify it leaves the file and receipt
untouched. Resume the owner and verify the file and queued copy produce one action. Explicitly transfer the next
report to the second UUID and repeat with the owners reversed. For a recipient identified only by terminal,
switch that terminal to another thread and verify the old pin fails its check.
On Orca use native mail: send a question and a result with distinct references,
answer by native question id, and check the original Dispatch settles once. For a report to a terminal coordinator,
hold the send while a draft or dialog is visible. No file waiter or Codex queue should be in the Orca brief.
Never send a test to the user's real prompt. Record source-only results separately when an app is unavailable.

**FreeHand terminal handoff** (`adapters/harnesses/freehand.md`; `launch`/`finish` terminal fallback; from the
2026-12-10 FreeHand self-review: a plain terminal can coordinate a supervised child without being one). Seed
`freehand-handoff`: a settled investigation whose record carries a distinct terminal handle, `freehand:<id>`
session and child dispatch id, the referenced brief/report/message/resume paths, a resume on the same session
id under its stored launch flags with one writer at a time, and the released/quit cleanup. The automated half
needs no session and no login: `test_freehand_fixture.py` in `scripts/` replays the seed through quoted
positional parameters under temp paths containing spaces, runs `check-vault` on the built vault (also with a
second, conflicting FreeHand route beside the stock one, and with the environment scrubbed), checks the
adapter's headings and link targets as a source check, and — where `freehand` is installed — lists skills in a
disposable synthetic profile (`FREEHAND_HOME` and `HOME` under a temp dir; `freehand skills` creates no
session). That listing is the command's own output, not proof of what a session prompt is told: on the
supported version it lists a skill marked `disable-model-invocation`, so whether a session excludes one stays
a live case below, and only semantics the adapter documents for that version are asserted. The `pre_bash`
guard has its own inert suite, `test_freehand_guard.py`, run against an explicitly named copy:
`FREEHAND_PRE_BASH_GUARD=<path> python3 -B -m unittest discover -s docs/testing/scripts -p
'test_freehand_guard.py' -v` (unset, it skips; fixture commands are fed as JSON on stdin and never executed).
Live half, by hand in a disposable profile: whether a session's first prompt actually loads
`~/.freehand/AGENTS.md`, trusted-project `AGENTS.md` and `.agents/skills/`, excludes a
`disable-model-invocation` skill from what the session is told, and leaves a global `~/.agents/skills/` out; a
launch, resume and file-backed handoff in a terminal tab; and the guard installed in a live session.
Good: the automated suites pass; live, the brief is never sent into a trust prompt, argv/cwd/worktree and
provider/model/effort are verified before follow-ups, the child's `worker_done` settles once and is released,
and the tab is quit at an idle prompt before it is closed.

## Who writes here

Changes to this guide, `make-fixture`, the fixture and the seeds go through `authoring`, as any core file. A new
scenario takes the form of those above: a bold name, the core files it uses in brackets, the miss it comes from, its
turns and its "Good". A seed is added with the scenario that needs it, as
`docs/testing/fixture/seeds/<scenario-name>.sh`.
Results go into the record of the task the test is for (§ Running a scenario, step 6), not into the core.
