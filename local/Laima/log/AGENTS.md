# local/Laima/log/: what happened, by day

One append-only file per day, `YYYY-MM-DD.md`, starting with `# YYYY-MM-DD` and a blank line:

```
- HH:MM [[task-id]] <event> — <detail> (<role> <harness:id>) → <evidence>
```

Write each line in the turn it happens with `.agents/skills/wrap-up/scripts/log-event`, which stamps the clock,
formats the line, and (with `--timeline`) appends to the task record's `## Timeline`.

- `<detail>` is one short clause: what happened, in 200 characters or fewer, 300 for a launch card (`log-event` warns
  above that). Keep longer context in the task record. Include worker release/hold or absence in `<detail>` or
  `--evidence` when relevant.
- `(<role> <harness:id>)` is optional. A `launched` line comes before the start, so it holds no address or id; those go
  into the record.
- `→ <evidence>` is optional (commit, PR, command result, or report path).
- Vault-level events use `[[laima]]` instead of a task id.

| Event | Write it when |
|-|-|
| `opened` | A task record is created |
| `launched` | Right before a session starts, with its card (`launch` step 4); `adopted: …` for one the user started |
| `handed-off` | A session's report is checked and recorded, passing work to the next step or follow-up brief |
| `asked` | A question is sent to the user (its own line in the record and `needs_user` first) |
| `answered` | The user answers and the task updates, or you answer a session dialog under root `AGENTS.md` § Authority |
| `failed` | A start, session or step fails; the task stays open |
| `finished` | A task closes; start `<detail>` with `delivered:`, `answered:` or `failed:` |
| `dropped` | A task closes without delivery; say why |
| `promoted` | A lesson, preference or fact moves into `knowledge/`, `user.md` or a project note |
| `wrap-up` | A wrap-up recorded work, repairs, or audit findings |
| `set-up` | Set-up changed the vault |

`consolidate` summarises a month into `YYYY-MM-summary.md` once ~30 days past and moves daily files to
`archive/<YYYY-MM>/`.
