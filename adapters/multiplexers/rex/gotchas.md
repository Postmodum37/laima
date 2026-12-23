# Rex gotchas

Facts about Rex that both Laima's task steps and a session working with Rex on its own have to know. Each has its
own heading, so that the Rex adapter can point to it where it applies. Rex's own guide, `rex skill show` (installed
for agents by `rex skill setup`), holds the general use, and this file only what it leaves out. Rex has no companion
skill in Laima, since a second skill named `rex` would clash with the one Rex installs.

## Outside Rex's terminals `rex` is not on the PATH

`rex` is on the PATH only in Rex's own terminals; elsewhere it is
`~/Library/Application Support/com.superlogical.rex/RexServer/Versions/Current/Rex Server.app/Contents/MacOS/rex`.
The path holds spaces: put it in double quotes. `/Applications/Rex.app/Contents/MacOS/rex` is not the command: on a
case-insensitive disk it starts a second copy of the app in the user's sight.

## A block outside your own Rex session needs `-s`

Give `-s` with every command that names a block outside the caller's own Rex session. A caller whose terminal
still carries a `$REX_SESSION` (set by older servers, and kept by a program when its tab moves to another session)
gets `block target … not found` for a full block id without it. `-s` takes the session id or, from API revision
31, the block's own full id. So whoever is to reach your block needs both of your ids, the `session_id` and
`block_id` that `rex whoami --json` prints; a new terminal sets `$REX_BLOCK` and no `$REX_SESSION`.

## A subagent inside your harness acts as you

A subagent or teammate inside your own harness inherits `$REX_BLOCK`: its `rex` commands act as
you, and its status shows as a second record on your block.

## A send types after any draft at the prompt

`rex send` types into a block's input as it stands: a draft left unsent there is submitted in front of the sent
text, as one message. Text before the sent text is the person's: give it back to them.

## `rex skill setup` makes Codex stop at Hooks need review

`rex skill setup` adds a start hook to Claude Code and to Codex. Codex then opens "Hooks need review" at every
launch until the user trusts the hook, and that prompt reports no status. It is the user's to answer: ask them to
trust it once, or a Codex session sits there unseen.

## An app setting action without a value changes the setting

An app setting action called without a value toggles it or moves to the next choice (`rex -C <client> actions
--json` gives each action's arguments). To read the Mac app's settings without changing them, use `defaults read
com.superlogical.rex`.

## `rex --version` is refused

`rex --version` is refused as an unknown flag; the version is `rex version`.
