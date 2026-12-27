# OMP setup

Version checked: OMP 19.8.15

Suggestions for a first install or a tool change (`set-up` § Harness setup files). Launching: [`omp.md`](../omp.md).

## Install and update

- **Install:** `curl -fsSL https://omp.sh/install | sh`, or `brew install can1357/tap/omp`
  ([README](https://github.com/can1357/oh-my-pi#install)).
- **Update:** `omp update --check` (works signed out), then `omp update` *(read, not run)*.
- **When a package mirror holds versions back:** use the install script. It downloads OMP's own release and checks it
  against a signed list of checksums; for one version, add `-s -- --binary --ref v<version>` after `sh`.

## Sign in

`omp login <provider>` for a plan or key, or the provider's key variable. Check with `omp models`, which lists only
providers that are ready to use. `omp auth export` and `omp auth key` print secrets.

OMP offers plan sign-ins that the plan's owner may not allow:

- **Claude plan: use an API key instead.** OMP's plan sign-in presents itself as Claude Code, and Anthropic prohibits
  tools that misrepresent their identity
  ([help article](https://support.claude.com/en/articles/13189465-log-in-to-your-claude-account)).
- **Cursor plan: use Cursor's own CLI.** Cursor says OMP's provider breaks its terms and can lead to an account ban
  ([forum answer](https://forum.cursor.com/t/167778)).
- **ChatGPT plan: the user decides.** OpenAI lists the tools that may use a plan, and OMP is not on
  [the list](https://learn.chatgpt.com/docs/sign-in-with-chatgpt) (2026-12-22). An API key is the clear route.

To leave a plan that is already signed in, the user runs `/logout` inside OMP.

## Suggested settings

Check with `omp config get <key>`, change with `omp config set <key> <value>`, undo with `omp config reset <key>`.

| Setting | Default | Suggested | Why |
|-|-|-|-|
| `composer.predictions` | `true` | `false` | After each turn the model is asked to guess the user's next message: a paid request nobody reads in a worker session. |
| `recap.enabled` | `true` | `false` | After 4 idle minutes the model is asked for a recap of the whole conversation, in finished worker sessions too. |
| `compaction.thresholdTokens` | `-1` | `300000` to `400000` | On a model with a 1M-token window the default lets a session grow to as much as 690K tokens, and every call reads all of it again. |
| `dev.autoqa` | `true` | `false` | The first tool problem the model reports opens a Yes/No question about sending reports to OMP's makers, and an unattended session waits on it *(read, not run)*. |
| `startup.setupWizard` | `true` | `false` | A new version can add setup screens or setting-default prompts, which open before a TUI brief is read *(read, not run)*. A new profile still needs `OMP_SKIP_SETUP=1` (`adapters/harnesses/omp.md` § Launch with a brief). |

**Global instructions:** OMP does not read other harnesses' global files. If the user keeps their rules in one, suggest
an `AGENTS.md` in `$(omp config path)` with the line `@<path to that file>`, so there is still one copy. Check with
`omp render-system`; delete the file to undo.
