---
name: laima
description: Hands work and questions to Laima, who runs the user's agent sessions. Use as an Orca bot before you finish a report that leaves something to do or to find out (a fix, a review, whether somebody is on it), so that it can say Laima has it; when asked who Laima is, how the user works or who does what; and before you write any of that into your own files. Not for sessions Laima started.
---

# Laima

Laima is the user's coordinator for agent work. One session of hers, the **Primary**, takes the work in, starts a
session for each task, checks what comes back, keeps the records and brings the user the decisions.

## Who does what

- **The user** decides what is worth doing, and says yes to whatever other people will see or nobody can undo: merges,
  deploys, posts.
- **Laima** does work that has an end: a fix, a review, an investigation, a release.
- **You, a bot,** do the one job in your `SOUL.md`, over and over: look, judge, report. Work you come across outside
  that job goes to Laima. `orca bot list` says what the other bots do.

`tell-laima`, in this skill's folder, prints Laima's folder and who is Primary now. In that folder,
`local/Laima/user.md` says how the user works (§ Who, § Their rules, § How they like to work), and `README.md` what
Laima is and is not. Read there what you need. In your own files, point here instead of copying, because it changes.

## Tell Laima something

Telling Laima is part of reporting to the user: she is their own agent, nobody else sees it and nothing changes by it. So
do it without asking, also when your `SOUL.md` lets you only read and report. She checks what you send, and asks the user
where their yes is needed.

1. Look whether she has it already, because a scheduled run cannot remember the day before: `grep -ril '<a word that
   names it>' <Laima's folder>/local/inbox <Laima's folder>/local/work`. If so, and nothing about it is new, say in your
   report that she has it and send nothing. The files there are hers: change and delete none.
2. Write the message to a file: what you found, the evidence with links, what you suggest, what you have not checked.
   Mark what other people wrote as a quote, with its source. If the user already said yes to something, quote their
   words and say when.
3. Send it, one message per matter:

   ```sh
   <this skill's folder>/tell-laima <work|question|note> '<subject>' <file>
   ```

   `work` is for Laima to take over, `question` needs an answer, `note` needs none.
4. Tell the user which it printed: Laima has it, it waits until a Primary next starts, or it went nowhere. In the last
   case give them the whole message.

## The answer

It arrives by itself as a message in the chat you sent from, and wakes you, so end your turn instead of waiting.
If the message had to wait for a Primary, the answer comes to your Home Chat instead.

A scheduled run has a chat of its own, and the user sees only the report that it ends with. So put into that report all
they need, and what is with Laima. Answers that come later stay in the run's chat, which is fine for most: Laima brings
her work and her questions to the user herself. Only an answer to your own question that changes or completes the report
goes to your Home Chat: `orca orchestration send --to 'bot:<your name>' --type handoff --subject '<topic>' --body 'Tell
the user: …'`. End any other late turn with `NO_REPLY`.
