# Upgrading an existing checkout to v0.3.0

For anyone whose Laima clone already holds a private vault in `local/` and sits at one of the published points
before v0.3.0: tag `v0.2.0`, an earlier `main`, or the `rework/full` branch. A fresh clone needs none of this; follow
the README's Quick start.

The core update is a fast-forward: v0.3.0 adds to the published history and rewrites none of it, so no rebase, reset
or force is needed. Your vault is ignored by the core's git, so the update leaves it alone, which is why the vault
needs a step of its own: the `set-up` skill carries your settings over to v0.3.0's roles and layout and asks before it
changes a line you wrote. Every command below runs from the clone's folder.

## Read this guide before you upgrade

An older checkout does not have this file yet. Fetch the release tag alone, which changes no branch and no file, and
read the guide from it:

```sh
git fetch origin tag v0.3.0 --no-tags
git show v0.3.0:docs/migrating-to-v0.3.0.md
```

To have your current Laima session check your checkout first, paste this prompt into it:

```text
Upgrade preflight. Its one write is `git fetch origin tag v0.3.0 --no-tags`; change no other file, branch, tag or vault
entry. Read the guide with `git show v0.3.0:docs/migrating-to-v0.3.0.md`, then run its "1. Before you start" checks and
report: my starting point, live sessions and open tasks, whether local/ is a git repository of its own (prove it as the
guide says before any `git -C local` command, and skip those commands if not), uncommitted core and vault changes,
commits of my own, and every file at a path v0.3.0 adds. End with what I must settle before step 2.
```

## What changes for an existing vault

Find your starting point with `git describe --tags --always` and `git branch --show-current`:

| Starting point | What your vault needs |
|-|-|
| `v0.2.0` (`c3c61a4`), or `main` before `rework/full` was merged (up to `ead32b4`) | Everything below |
| `rework/full` (`1aaeed7`) | Only § Roles pools, the vault structure check, the `Design` index section and the `Notes areas` line format |

- **Roles.** The `builder`, `planner`, `investigator` and `researcher` roles are gone; `worker` and `fast-worker`
  replace them, and each step is now an action in `actions/`. Rows in `local/Laima/setup.md` § Roles carry over with
  their cells unchanged:

  | Row before | Row in v0.3.0 |
  |-|-|
  | `builder` | `worker` |
  | `builder (<qualifier>)` | `worker (<qualifier>)` |
  | `planner` | `worker (plan)` |
  | `investigator`, `investigator (bounded sweep)` | `worker (investigate)`, `worker (investigate, bounded sweep)` |
  | `researcher` | `worker (research)` |
  | none | `fast-worker`, empty until you choose a route |

  A step row equal to the `worker` row can go. An empty row is a hold: Laima asks you rather than borrowing another
  role's route. A cell may now hold a pool of several routes (`templates/setup.md` § Roles).
- **Task folders.** A new task gets a folder, `local/work/<id>/`, holding its record with its briefs, reports and
  messages. A flat record, `local/work/<id>.md`, stays flat until it finishes and is archived as it is: do not convert
  it. Its briefs and reports stay in your old task-workspaces folder.
- **Workspaces.** In `setup.md` § Workspaces, `Task folders` becomes `Staging folders` and `Task-folder workspace`
  becomes `Staging workspace`, keeping their paths, and a new `Task folders: local/work/<task-id>/` line is added. The
  staging folder still takes sessions with no project and sessions without vault access.
- **Report route.** Primary's report route is now a file, `local/Laima/primary-address`, kept out of the vault's
  history. `local/.gitignore` gains `*.tmp`, `.*.md.*` and `Laima/primary-address`.
- **Where documents go.** `local/Laima/AGENTS.md` now gives each kind of document one home, with a new
  `local/Laima/design/` for decisions that span tasks and a `Design` section in `index.md`. `check-vault --structure`
  lists what departs from those homes. Files move only through a manifest you agree to, run as a task of its own;
  nothing moves during the upgrade.
- **Notes areas.** Each line in `user.md` § Notes areas opens with its path in backticks, so the checks can read it.

## 1. Before you start

Let running sessions finish. A worker started before the upgrade holds a brief written for the old roles and may cite
role files v0.3.0 removes, such as the old builder role's. Have Laima collect its report or close it, then end Laima's
own session, so nothing writes the vault while you upgrade. Your multiplexer's session list shows what is still live.

Prove that the vault is a git repository of its own before any `git -C local` command, here and later. Without
`local/.git`, git looks upward and `git -C local` acts on the core instead:

```sh
test -d local/.git && test "$(git -C local rev-parse --show-toplevel)" = "$(cd local && pwd -P)" && echo "vault: own repository"
```

If it prints nothing, skip every `git -C local` command in this guide; `set-up` creates the vault's repository in
step 4. Then look for anything an update could stop on:

```sh
git status --short                 # core changes; of local/, only the five guides the core tracks, if edited
git log --oneline HEAD --not --remotes   # commits of your own, on a branch or detached
for f in local/work/*.md; do [ -d "${f%.md}" ] && echo "folder named like a flat record: ${f%.md}"; done
git rev-parse -q --verify 'v0.3.0^{commit}' >/dev/null || echo "STOP: fetch the tag first, as above"
git diff --name-only --diff-filter=A HEAD v0.3.0 | while IFS= read -r f; do
  { [ -e "$f" ] || [ -L "$f" ]; } && echo "in the way: $f"; done
```

The second loop lists folders in `local/work/` named like a flat record: v0.3.0 reads such a folder as that task's
folder, so `check-vault` and `open-tasks` stop on it. Rename or move each before you start Laima on v0.3.0, leaving
the record as it is. The last loop lists files at paths v0.3.0 adds. Git refuses to overwrite an untracked one, but
overwrites an ignored one unless told not to, so every merge and switch below passes `--no-overwrite-ignore`.

In the first command, a `local/` path other than those five guides (`local/work/AGENTS.md`,
`local/Laima/{,log/,knowledge/,projects/}AGENTS.md`) means the core's `.gitignore` no longer covers your vault: stop
and find out why.
With the vault's own repository, list its uncommitted changes:

```sh
test -d local/.git && test "$(git -C local rev-parse --show-toplevel)" = "$(cd local && pwd -P)" && git -C local status --short
```

They can stay: the snapshot keeps them as they are, and `set-up`'s commit in step 4 takes them into the vault's own
history, which is never pushed.

## 2. Take a snapshot

Copy the vault, with its history and the files its own git ignores, into a new private folder beside the clone, and
record where the core stands. `mktemp -d` makes a fresh folder only you can read, so nothing already there is
overwritten:

```sh
snap=$(mktemp -d "$(dirname "$(pwd -P)")/laima-pre-v0.3.0.XXXXXX") && chmod 700 "$snap" &&
  git rev-parse HEAD > "$snap/core-head" && git branch --show-current > "$snap/core-branch" &&
  cp -pR local "$snap/local" && delta=$(rsync -anci --delete local/ "$snap/local/") && test -z "$delta" &&
  echo "snapshot: $snap" || echo "STOP: no exact snapshot"
```

`cp -pR` copies symbolic links as links, and the `rsync` dry run compares the two trees without following them; it
prints nothing, and exits 0, when they match (macOS's rsync does not compare where a link points). Go on only after
the `snapshot:` line.

Write down the printed path: the rollback needs it. Nothing is committed, tagged or staged in the vault, so your
private untracked files stay untracked. The copy holds private data: keep it out of synced or shared folders.

## 3. Update the core

```sh
git fetch origin --tags
```

Then take the case that matches. Each command runs only if the one before it succeeded, and git aborts without
changing anything when a file is in the way: move that file out of the clone, rerun, and compare it with the new file
afterwards.

- **On `main` with no commits of your own:** `git merge --ff-only --no-overwrite-ignore v0.3.0`.
- **Detached at `v0.2.0`, or another commit, with no commits of your own:** run the two commands of the next case.
- **On `rework/full` with no commits of your own:** switch to `main`, which carries everything `rework/full` had,
  then fast-forward it. `git switch main` makes a local `main` from `origin/main` when there is none. Your
  `rework/full` branch stays as it was.

  ```sh
  git switch --no-overwrite-ignore main && git merge --ff-only --no-overwrite-ignore v0.3.0
  ```
- **With commits of your own:** `--ff-only` refuses. Keep them by merging, which adds a merge commit and rewrites
  nothing. On `main`: `git merge --no-overwrite-ignore v0.3.0`. From `rework/full`, bring your commits across:

  ```sh
  git switch --no-overwrite-ignore main && git merge --ff-only --no-overwrite-ignore v0.3.0 &&
    git merge --no-overwrite-ignore rework/full
  ```
- **With edits to the five vault guides** (`local/**/AGENTS.md` in `git status`): v0.3.0 can change them, so the
  merge refuses. The snapshot holds your edited copies; after its `snapshot:` line, `git restore -- <path>` drops an
  unstaged edit. A staged one is in the index, which the snapshot does not hold: save it first with
  `git diff --cached -- local > "$snap/staged-guides.patch"`, then `git restore --staged --worktree -- <path>`.
  Update, then carry what you still need from `$snap/local` into your own notes.
- **With uncommitted edits to other tracked core files:** commit them on a branch of their own first, then treat them as
  commits of your own. `git commit -a` takes changed tracked files only, never untracked ones, and the commit stays
  in your clone unless you push it. Run this once: on a rerun the branch exists and `git switch -c` stops the chain,
  so go on from `git switch --no-overwrite-ignore main`:

  ```sh
  git switch -c my-core-edits && git commit -am "My core edits before v0.3.0" &&
    git switch --no-overwrite-ignore main && git merge --ff-only --no-overwrite-ignore v0.3.0 &&
    git merge --no-overwrite-ignore my-core-edits
  ```

  (From `rework/full`, `git switch main` makes `main` as above.) A conflict stops the last merge for you to resolve;
  `git merge --abort` returns to the state before it.

Check the result: `git describe --tags` prints `v0.3.0`, followed by `-<n>-g<hash>` when you merged commits of your
own, and `git status --short` lists nothing new. `git diff "$(cat "$snap/core-head")" -- local` shows how the five
vault guides the core tracks (`local/**/AGENTS.md`) changed.

## 4. Carry the vault over

First record the vault's findings before `set-up` touches it, read by v0.3.0's rules. The core update did not change
the vault, so this is the vault as it was; an older vault often already has findings, archived records included:

```sh
test -e "$snap/check-before.txt" ||
  .agents/skills/wrap-up/scripts/check-vault --vault local --include-archive --structure > "$snap/check-before.txt"
```

`snap` is the path step 2 printed; a repeat run keeps the first baseline.

Then start a fresh session of your harness from the clone, so it loads v0.3.0's instructions, and paste this prompt:

```text
The core is now v0.3.0. Run set-up after a core update, following docs/migrating-to-v0.3.0.md "4. Carry the vault
over". First prove local/ is a git repository of its own as the guide's step 1 shows; if it is not, tell me and ask
before creating it. Ask before each change to a line I wrote, leave alone what an earlier run already applied, and
list what I postpone under "Not asked yet". Then run the guide's "5. Check the result" commands and report each result.
```

`set-up` reads `core_rev` in `local/Laima/setup.md`, compares your vault with the new templates and roles, and asks
before applying each change above: the role rows, the `fast-worker` row, pools, the workspace lines and the
`local/.gitignore` entries. It never overwrites a line you edited. An answer you postpone is listed under "Not asked
yet" in `setup.md`, and the next run asks it. It ends by setting `core_rev` to the new commit and committing the vault.
Run again, it changes nothing.

To see beforehand what it will flag, run the vault check yourself. It only reads:

```sh
.agents/skills/wrap-up/scripts/check-vault --vault local --include-archive --structure
```

Add `--tasks-dir <your staging folder>` when `setup.md` names one. A `legacy-role-row` warning is a row from the table
above, and `missing-role-row` names a new row such as `worker` or `fast-worker`. Structure warnings (notes named like
a task, unindexed notes, entries no guide names) are advice: `set-up` offers a structure repair as a separate task,
with a manifest of each move for you to agree to, and you can decline it.

Report routes start fresh: the first Primary session after the upgrade records its own route in
`local/Laima/primary-address`. A route left there by a session that has stopped is replaced only once the multiplexer
shows that session gone.

## 5. Check the result

```sh
git status --short                                                    # nothing from local/
grep '^core_rev:' local/Laima/setup.md; git rev-parse --short HEAD    # the same commit
.agents/skills/wrap-up/scripts/open-tasks                             # your open tasks, flat and folder records
```

With the vault's own repository, `set-up`'s commit is on top of your history:

```sh
test -d local/.git && test "$(git -C local rev-parse --show-toplevel)" = "$(cd local && pwd -P)" && git -C local log --oneline -3
```

Compare the vault check with the baseline from step 4:

```sh
.agents/skills/wrap-up/scripts/check-vault --vault local --include-archive --structure > "$snap/check-after.txt"
diff "$snap/check-before.txt" "$snap/check-after.txt"
```

A line only in the new file came with the upgrade: settle it before relying on the vault. A line in both is
inherited: it predates the upgrade, and an archived record stays as it is, since records are kept for good. A line
only in the baseline, such as `legacy-role-row`, is one `set-up` fixed. Running steps 3 and 4
again changes nothing: the merge reports `Already up to date`, and `set-up` writes nothing when no answer changed.

## Dashboards of your own

A dashboard over `local/work/` that matches records by folder sees only flat records, since a folder record sits one
level down. In an Obsidian Base, for example, the filter `file.folder == "work"` misses every new task. This filter
matched both layouts and only open records:

```yaml
filters:
  and:
    - or:
        - file.folder == "work"
        - file.folder == "work/" + file.basename
    - not:
        - file.inFolder("work/archive")
    - note.id == file.basename
    - note.closed.isEmpty()
```

Check a dashboard against `.agents/skills/wrap-up/scripts/open-tasks`, which lists the open records. Quote a YAML
value that starts with `[[`, since parsers differ on it. The upgrade changes no dashboard of yours; edit one only if
it misses records.

## Rolling back

The rollback returns the core to the commit the snapshot recorded and puts the snapshot's vault back, while keeping the
upgraded vault, with its history, beside the snapshot. It deletes nothing and reverts no commit, so vault work done
since the upgrade stays in that kept copy. Set `snap` to the path step 2 printed, and end every session first.

1. **Check the snapshot and the core.** `snap` must name a snapshot holding the vault copy and a commit:

   ```sh
   test -n "$snap" && test ! -L "$snap" && test -d "$snap/local" && test ! -L "$snap/local" &&
     git cat-file -e "$(cat "$snap/core-head")^{commit}" && echo "snapshot ok" || echo "STOP: not a snapshot"
   ```

   Then the core: `git status --porcelain --untracked-files=no` should print nothing. Commit or move other
   changes first; for an edited vault guide, copy out what you want to keep, then reset it as step 3 does (save a
   staged edit's patch before `git restore --staged --worktree -- <path>`), since step 2 refuses while it differs.
2. **Return the core**, without moving any branch; git aborts if a file is in the way:

   ```sh
   git switch --no-overwrite-ignore --detach "$(cat "$snap/core-head")"
   ```

   To work on a branch there, `git switch -c <new-name>` (it refuses a name in use), or switch to
   the branch you started on when it still points there, as an untouched `rework/full` does
   (`cat "$snap/core-branch"` names it).
3. **Set the upgraded vault aside and restore the snapshot's.** The tests refuse when `local` is a link or the
   set-aside name is taken; then nothing has moved. After the move they refuse if `local` reappeared:

   ```sh
   test ! -L local && test ! -e "$snap/local-v0.3.0" && test ! -L "$snap/local-v0.3.0" &&
     mv local "$snap/local-v0.3.0" && test ! -e local && test ! -L local && cp -pR "$snap/local" local &&
     delta=$(rsync -anci --delete "$snap/local/" local/) && test -z "$delta" && echo restored ||
     echo "STOP: see which test failed before going on"
   ```
4. **Check:** `git status --short` lists nothing from `local/`, and with the vault's own repository this shows the
   commit the vault had before the upgrade:

   ```sh
   test -d local/.git && test "$(git -C local rev-parse --show-toplevel)" = "$(cd local && pwd -P)" && git -C local log -1
   ```

   `$snap/local-v0.3.0` keeps the upgraded vault and its history.

To upgrade again later, start from step 2. Once you are settled on
v0.3.0, delete the snapshot folder yourself when you no longer need it.
