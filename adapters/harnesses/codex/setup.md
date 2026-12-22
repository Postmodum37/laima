# Codex setup

Version checked: Codex CLI 0.179.0

Suggestions for a first install or a tool change (`set-up` § Harness setup files). Launching: [`codex.md`](../codex.md).

## Install and update

- **Install:** `curl -fsSL https://chatgpt.com/codex/install.sh | sh`, or `brew install --cask codex`
  ([README](https://github.com/openai/codex#installing-and-running-codex-cli)).
- **Update:** `codex update` *(read, not run)*, `brew upgrade --cask codex`, or the install script again.
- **When a package mirror holds versions back:** use the install script. It downloads OpenAI's own release and checks
  its SHA-256. Homebrew can trail a new release.

## Sign in

`codex login` with a ChatGPT plan, or `printenv OPENAI_API_KEY | codex login --with-api-key` for per-token billing
([authentication](https://developers.openai.com/codex/auth)). Check with
`codex login status >/dev/null 2>&1 && echo signed in`: the hidden text can hold an email or part of a key.

## Suggested settings

In `~/.codex/config.toml`; remove the line to undo. Check (prints each key that is set after its table; it counts only
under the table named below):

```sh
awk '/^[[:space:]]*\[/{t=$0} /^[[:space:]]*(tui\.|agents\.)?(auto_recap|default_subagent_)/{print t, $0}' ~/.codex/config.toml
```

| Setting | Default | Suggested | Why |
|-|-|-|-|
| `auto_recap` under `[tui]` | `true` | `false` | From three turns on, a session out of focus for 30 minutes asks the model for a recap, which nobody reads in a worker session *(read, not run)*. |
| `default_subagent_model` and `default_subagent_reasoning_effort` under `[agents]` | unset | a cheaper model and effort the user allows for helpers | A helper started without a model runs on its parent's model and effort, so a costly session gets costly helpers *(read, not run)*. |
