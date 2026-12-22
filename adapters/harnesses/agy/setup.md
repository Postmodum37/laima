# Antigravity CLI setup

Version checked: Antigravity CLI (agy) 1.6.2

Suggestions for a first install or a tool change (`set-up` § Harness setup files). Launching: [`agy.md`](../agy.md).

## Install and update

- **Install:** `curl -fsSL https://antigravity.google/cli/install.sh | bash`
  ([get started](https://antigravity.google/docs/getting-started)), or `brew install --cask antigravity-cli`.
- **Update:** `agy update`, which works signed out. The script's build also updates itself in the background.
- **When a package mirror holds versions back:** use the install script. It downloads Google's own release and checks its
  SHA-512. It leaves an existing `~/.local/bin/agy` alone, so update that one with `agy update`.

## Sign in

`agy login` with a personal Google account or a work account that has an Antigravity plan, or a Gemini API key for
per-token billing ([authenticate](https://antigravity.google/docs/install?tab=cli)). Check with
`agy login --status >/dev/null 2>&1 && echo signed in`: the exit code answers, and the hidden text can name the account.

**Plan terms:** Google permits the unmodified `agy` run directly, in headless mode or as a tool of another harness. It
prohibits using the plan's sign-in in other software, using `agy` as a raw model proxy, and sharing one person's plan
([FAQ](https://antigravity.google/docs/faq), checked 2026-12-22).

## Suggested settings

In `~/.gemini/antigravity-cli/settings.json` or `/config`; remove the key to undo. Check with
`jq '{artifactReviewPolicy, useG1Credits}' ~/.gemini/antigravity-cli/settings.json`.

| Setting | Default | Suggested | Why |
|-|-|-|-|
| `artifactReviewPolicy` | `asks-for-review` | `always-proceed`, if `agy` runs unattended | A worker that asks for feedback on its plan waits until someone answers *(read, not run)*. |
| **Enable Telemetry**, in `/config` only | not documented | off for private work | While on, Google collects interactions to improve Antigravity and its models. It is saved with the account. Business accounts always have it off *(read, not run)*. |

`useG1Credits` (paid credits after the plan runs out) is off by default. If the file has it `true`, ask whether the user
wants unattended sessions to spend credits.
