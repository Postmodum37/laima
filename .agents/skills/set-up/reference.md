# Set-up reference: cold-path procedures

Linked from [`.agents/skills/set-up/SKILL.md`](SKILL.md).

## Repair the vault's structure

For `check-vault --structure` warnings, most often on a vault older than `local/Laima/AGENTS.md` § Where each kind of
document goes. New writes follow those rules at once. An existing file moves only through a manifest the user agrees
to, because links, history and the user's own areas depend on where it is. Run it as a task of its own; the manifest
is that task folder's `plan.md`.

1. **Inventory.** List each warning of `.agents/skills/wrap-up/scripts/check-vault --vault local --structure`, one per
   class, and expand the class you are drafting entries for with `--detail <rule>`, which gives each file's paths and
   counts. Add the two shapes the script leaves to judgment: research kept in `Laima/knowledge/` (read the notes largest
   first, `wc -c local/Laima/knowledge/*.md | sort -rn`, against the knowledge guide's template) and a plan or research
   for one task kept outside its task folder (a note named like a task id usually is one). Read `user.md` § Notes areas:
   its line holds for its area. Read no file that may hold a secret, such as an env file; ask what it is. Done when each
   warning and candidate has an entry.
2. **Draft the manifest** from the template below, one entry per change, choosing the disposition that moves least:
   - `name-collision`: keep both files. Links meaning the note take its path (`[[notes/<name>]]`) and `[[<id>]]`
     keeps meaning the record. A rename is the user's choice; its entry lists every inbound link it rewrites.
   - `nested-instructions`: keep the file in place and describe it as frozen data in its area's § Notes areas line.
     One the user's harness loads on a read beside it (harness adapter § Instruction files it loads) stays a risk in
     place: offer a harness setting that excludes it, which is the user's to make, or a rename whose entry lists
     every citation it breaks. Propose a rename only when no file cites its path or the user accepts the break.
   - Research in `knowledge/`: keep the file where it is or move it into the task folder it came from, and shorten
     the knowledge note to the finding and a link.
   - `task-named-folder`, or a task's plan or research found elsewhere: move it into that task's folder when its
     name is free there, or link it from the record and leave it.
   - `unindexed-project`, `orphan-note`, `broken-link`: the line to add to or drop from `index.md` or a project note.
   - `unlisted-entry`: the question for the user; the answer becomes a § Notes areas line or a move.
   - `symlink`: the question for the user, naming the link and never what it points at. The check follows and
     reads none, so nothing behind one was checked; a linked `user.md` or `index.md` stops its checks with an error.

   Done when every entry names its source, target, reference checks and undo. The check's `<name>` is the file's
   or folder's name without `.md`, matched as plain text in any case, so that `[[name]]`, `[[folder/name]]`,
   `[[NAME.md]]` and a path in a data file all show; a line that only mentions the word is listed as left alone.
3. **Ask** with the manifest, recording the question and answers in the record. Done when the user has agreed,
   changed or dropped each entry.
4. **Apply** agreed entries one at a time, from the Laima folder. Before the first, prove that `local/` is its own
   repository, since without `local/.git` a `git -C local` command acts on the core and would stage the vault into
   it:

   ```sh
   test -d local/.git && test "$(git -C local rev-parse --show-toplevel)" = "$(cd local && pwd -P)"
   ```

   On failure stop and run `set-up`. Then commit the vault as `wrap-up` step 9 does, which skips a clean tree. For
   each entry: run its before-check, make the change, rewrite only the lines the entry lists, run its after-check
   and commit the entry alone, naming the files it rewrote (`git -C local add -- <files>`, then `git -C local
   commit -qm "<id>: structure repair <n>"`). A move or rename stages itself. With `src` and `dst` as plain paths
   relative to `local/`, it runs in a subshell so your folder stays the Laima folder, refuses a symbolic link
   anywhere on either path and never overwrites:

   ```sh
   ( cd local && real() { d=$(dirname "$1"); [ "$d" = . ] || [ "$(cd "$d" && pwd -P)" = "$(pwd -P)/$d" ]; } &&
     test -e "$src" && test ! -L "$src" && test ! -e "$dst" && test ! -L "$dst" && real "$src" && real "$dst" &&
     if git ls-files --error-unmatch -- "$src" >/dev/null 2>&1; then git mv -- "$src" "$dst"
     else mv -n -- "$src" "$dst"; fi && git add -- "$dst" )
   ```

   Stop and ask at the first check that differs from the entry. Done when each agreed entry has its commit and
   matching checks.
5. **Verify:** rerun `check-vault --vault local --structure`. Done when each warning is fixed or the record names it
   as kept by the user.

```markdown
### <n>. <warning or candidate, in a line>
- Source: <vault path>
- Target: <vault path, or "stays">
- Change: <move | rename | link rewrite | index line | Notes areas line | none>
- Before: `grep -rniF --exclude-dir=.git -e '<name>' -- local` → <expected: each line linking or citing it>
- After: <the same command with the old name, then the new> → <expected>
- Undo: `git -C local revert <the entry's commit>`
- User: <agreed | changed | dropped, in their words>
```
