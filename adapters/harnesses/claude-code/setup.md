# Claude Code setup

Version checked: Claude Code 2.1.355

Suggestions for a first install or a tool change (`set-up` § Harness setup files). Launching:
[`claude-code.md`](../claude-code.md).

## Install and update

- **Install:** `curl -fsSL https://claude.ai/install.sh | bash` ([setup](https://code.claude.com/docs/en/setup)). This
  build updates itself. Homebrew, WinGet and Linux package installs do not: upgrade those with the package manager.
- **Update:** `claude update`. `claude doctor` shows the install method, the channel and the last update attempt.
- **When a package mirror holds versions back:** use the install script. It downloads Anthropic's own release and checks
  its SHA-256; `bash -s <version>` picks one version. Homebrew's `claude-code` is about a week behind by design
  (`claude-code@latest` is not).

## Sign in

`claude auth login` with a Claude plan or a Console account, or an API key in `ANTHROPIC_API_KEY`
([authentication](https://code.claude.com/docs/en/authentication)). A plan may be used in Claude Code itself, not
through another tool's sign-in. Check without showing the account:

```sh
claude auth status --json | jq '{loggedIn, authMethod, apiProvider, subscriptionType}'
```

`ANTHROPIC_API_KEY` in the environment wins over a plan once approved, and then every session is billed per token: unset
it to stay on the plan.

## Suggested settings

In `~/.claude/settings.json`; remove the key to undo. Check with `jq '.<key>' ~/.claude/settings.json` (`null` means the
default).

| Setting | Default | Suggested | Why |
|-|-|-|-|
| `promptSuggestionEnabled` | `true` | `false` | After a turn the session's model is asked to guess the user's next prompt. Each request is small, but nobody reads it in a worker session. |
| `awaySummaryEnabled` | on | `false` | From three turns on, a session left in the background for 3 minutes asks the model for a recap. |
| `syncClaudeAiSkills` | unset (syncs) | `false`, unless the user wants those skills in the terminal | With a claude.ai sign-in, the descriptions of the skills enabled there load into every session, workers included: 15 of them cost about 4K tokens. |
| `skipDangerousModePermissionPrompt` | unset | `true`, by the user | Without it the first bypass launch on a machine stops at a warning before the brief. The user reads and accepts that warning once in their own `claude --dangerously-skip-permissions`, which writes the key. |

**Usage credits** (plan accounts) keep sessions running past the plan's limit for extra money, and without a monthly
limit the spend is unlimited. Suggest off, or on with a monthly limit: the user sets it with `/usage-credits`. `/usage`
shows a credits row when they are on.
