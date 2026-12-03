# Orca reference: cold-path operations

Cold-path procedures and details linked from [`orca.md`](../orca.md).

## Terminal tab details

### Shell-integration wrappers

Orca's `bin/` holds no harness wrapper binaries, though its terminal shell integration defines `codex` and `claude`
shell functions (`codex` prepends `-c shell_environment_policy.set.ORCA_*` and `--no-daemon`; `claude` wires Orca's
hook plugin before `exec claude`). Single-quote the outer `--command` value in `orca terminal create` and escape inner
single quotes, or pass the brief as a file path so quoting stays simple.

### Verifying live process argv via `processId`

`orca terminal show --terminal <handle> --json` does not expose `foreground.cwd` or `foreground.argv`. When
project-required flags must be verified against the live argv, walk the descendants of the `processId` recorded from
`orca terminal create` (on macOS `processId` is `/usr/bin/login`, whose child is the login shell and grandchild is the
harness):

```sh
ps -eo pid=,ppid=,args= | awk -v r=<processId> '{p[$1]=$2;a[$1]=$0} END{s[r]=1;c=1;while(c){c=0;for(i in p)if(!s[i]&&s[p[i]]){s[i]=1;print a[i];c=1}}}'
```

### Attaching supervision to a custom-argv terminal

To add Orca orchestration supervision (`worker_done`, `worker-read`, `dispatch:<id>`) to a custom-argv terminal:

1. Start the harness in the terminal without an initial prompt.
2. Wait for the harness prompt with:
   ```sh
   orca terminal wait --terminal <handle> --for tui-idle --timeout-ms 20000 --json
   ```
3. Attach the task:
   ```sh
   orca orchestration worker-start --environment local --terminal <handle> \
     --task-title "<name>" --spec-file "<brief-file>" --keep-open --json
   ```

Note that `worker-release` leaves externally attached `--terminal` tabs open (`state: "retained", reason:
"user_requested"`), so close the terminal tab afterwards per `orca.md` § Close a session.

## Split panes, sidebar cards and adoption

### Split helper panes

A helper program the user wants to watch beside a worker goes in a split pane of the worker's tab:

```sh
orca terminal split --terminal <worker-handle> --direction vertical --command 'cd <folder> && <program>' --json
```

`terminal split --json` returns `.result.split.{handle, tabId, paneRuntimeId, leafId}` (without `processId`). The
split pane shares the worker's tagged `tabId`, so it appears under the task's tab in `orca.md` § See all sessions;
record its handle and close it with its worker.

### Sidebar status cards and PR/issue references

Where a task runs in its own Orca workspace, mirror short checkpoints onto the sidebar card and link its PR or issue:

```sh
orca worktree set --worktree <selector> --comment "<short status>" --workspace-status in-progress|in-review|completed --json
orca reference add <pr-or-issue-url> --worktree <selector> --json
```

`reference add` accepts PR, MR and issue URLs (bare repository URLs are rejected).

### Adopting a user-started session

Find the session's handle and current tab title in `orca terminal list --include-visual-layouts --json` and tag the
tab with:

```sh
orca terminal rename --terminal <handle> --title "<current-title> [laima task=<task-id> adopted]" --json
```

## Answering a dialog in your authority

Orca has no named key verbs. For a dialog within your authority (`AGENTS.md` § Authority):

1. Read the rendered screen (`orca.md` § Read a session).
2. Send raw escape bytes without `--enter`:
   - Down: `--text $'\x1b[B'`
   - Up: `--text $'\x1b[A'`
   - Escape: `--text $'\x1b'`
3. Read the screen again to confirm the intended option is selected.
4. Confirm with `orca terminal send --terminal <handle> --enter --json`.

For a free-text option, select `Type something.`, send the literal text with `--text '<answer>'` and no `--enter`,
read it on the screen, then send `--enter` *(free-text flow read, not run)*. Raw sends without `--enter` bypass the
prompt guard, so use them only on dialogs within your authority.

## Non-reporting wait, history paging and session search

- **Non-reporting session wait:** run in the background:
  ```sh
  orca terminal wait --terminal <handle> --for tui-idle --timeout-ms <ms> --json
  ```
  Use `--for exit` for a non-interactive command.
- **Accumulated history paging:** `orca terminal read --terminal <handle> --limit <n> --json` returns a strip-escaped
  stream (page with `--cursor <nextCursor>`). Unsuitable for TUIs that repaint; prefer `--screen`.
- **Cross-harness session search:** when Agent Session Search is enabled (`orca search --index-status --json` shows
  `enabled: true`), `orca search "<phrase>" --path <dir> --json` searches past conversations across indexed harnesses
  and returns each hit's `resumeCommand`.

## After a reboot

*(read, not run)* Orca's daemon keeps workspace definitions and saved agent-resume state across restarts, while
runtime-issued terminal handles (`term_…`) become stale (`terminal_handle_stale`). Sleeping workspaces reopen their
saved terminals and agents only when activated.

After a reboot, logout or Orca restart:
1. Start again in an Orca terminal or native chat so your address is fresh.
2. Inspect `orca orchestration worker-list --environment local --json`, `orca terminal list --include-visual-layouts
   --json`, `orca agent list --json` and each open task record.
3. For each step that still needs a session:
   - If its tab and agent came back, record the new handle, re-apply its tab-title tag if missing, and message it your
     new report address.
   - If only a shell returned or the tab is gone, close any leftover shell you launched and resume the step via
     `launch` § Resume a closed session in its original folder with its recorded flags and your new address.
4. Adopted sessions are the user's to restart.
