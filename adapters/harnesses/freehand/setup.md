# FreeHand setup

Version checked: FreeHand 0.2.0

Suggestions for a first install or a tool change (`set-up` § Harness setup files). Launching:
[`freehand.md`](../freehand.md).

## Install and update

- **Install:** `uv tool install --python 3.12 freehand-ai` from PyPI, or the script in the
  [README](https://github.com/microsoft/FreeHand#install), which builds the newest source from GitHub.
- **Update:** `uv tool upgrade freehand-ai`, or `freehand update` *(read, not run)*. FreeHand is in preview: read the
  release notes first.
- **When a package mirror holds versions back:** use the script, or
  `uv tool install --python 3.12 git+https://github.com/microsoft/FreeHand@v<version>` *(both read, not run)*. Neither
  has a published checksum.

## Sign in

`freehand login` with a ChatGPT Plus or Pro plan, which uses
[OpenAI's sign-in for open-source tools](https://developers.openai.com/siwc/token-sharing-open-source), or
`freehand login openai` / `freehand login anthropic` for an API key. A Claude plan cannot be used
([usage](https://github.com/microsoft/FreeHand/blob/main/docs/usage.md)). Check with
`freehand status >/dev/null 2>&1 && echo signed in`: the hidden text can hold an email.

## Suggested settings

None. Commands see every variable in the environment, keys included. `shell_environment_policy` can hide those, but then
tools that sign in through a variable such as `GH_TOKEN` stop working, so leave it to the user.
