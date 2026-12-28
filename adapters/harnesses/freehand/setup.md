# FreeHand setup

Version checked: FreeHand 0.2.1

Suggestions for a first install or a tool change (`set-up` § Harness setup files). Launching:
[`freehand.md`](../freehand.md).

## Install and update

- **Install:** `uv tool install --python 3.12 freehand-ai` from PyPI, or the script in the
  [README](https://github.com/microsoft/FreeHand#install), which builds the newest source from GitHub.
- **Update:** `uv tool upgrade freehand-ai` for `uv tool` installs, or `freehand update` (tracks `main`) for
  `install.sh` script installs *(script update read, not run)*. FreeHand is in preview: read the release notes first.
  From `0.2.1`, interactive CLI sessions auto-update by default—`install.sh` installs switch the launcher in the
  background for future sessions and support `freehand update --rollback`, while eligible `uv tool`, `pip` and `pipx`
  installs update in place after sessions exit without `--rollback` *(background auto-update read, not run)*.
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

- **`auto_update` (`~/.freehand/config.json`):** default `true` (since `0.2.1`); suggest `false` on `uv tool`, `pip`
  or `pipx` installs so preview updates wait for a release-note check while daily update notices stay on. Check with
  `jq '.auto_update' ~/.freehand/config.json` (`null` means the default); undo by removing the key or setting `true`
  (`"update_check": false` or `FREEHAND_NO_UPDATE_CHECK=1` also disables notices).
- **`shell_environment_policy`:** leave to the user. Commands see every variable in the environment, keys included;
  hiding variables can stop tools that sign in through an env var such as `GH_TOKEN`.
