# Pi setup

Version checked: pi 1.11.0

Suggestions for a first install or a tool change (`set-up` § Harness setup files). Launching: [`pi.md`](../pi.md).

## Install and update

- **Install:** `curl -fsSL https://pi.dev/install.sh | sh`, which needs Node.js 22.19 or newer and npm
  ([quickstart](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/quickstart.md)) *(read, not
  run)*.
- **Update:** `pi update` *(read, not run)*.
- **When a package mirror holds versions back:** the script and `pi update` both download through npm. Take the build
  for your system from the [latest release](https://github.com/earendil-works/pi/releases/latest) instead, check it
  against `SHA256SUMS` there, and unpack it: `pi` runs from that folder without Node. Update it the same way; `pi update`
  does not replace this build *(read, not run)*.

## Sign in

`pi auth login <provider>` in a terminal, with `--api-key` to save a key, or the provider's key variable ([plans pi
supports](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/subscriptions.md)). The check is in
`adapters/harnesses/pi.md` § Gotchas, the rule for Claude in its § Launch with a brief. A ChatGPT plan is allowed:
OpenAI lists pi among [the tools that may use one](https://learn.chatgpt.com/docs/sign-in-with-chatgpt) (2026-12-22).

## Suggested settings

None.
