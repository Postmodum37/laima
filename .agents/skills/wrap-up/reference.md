# Wrap-up reference

Cold-path procedure linked from [`.agents/skills/wrap-up/SKILL.md`](SKILL.md).

## Session ownership

If another session owns the vault or ownership is uncertain, inspect permitted evidence and discuss only.
Leave reports, queues, dispatch, answers, writes and cleanup to the owner. Explicit delegation covers only
the named action. Agree on report recipient and session retention or release before acting.

Take over only on explicit user designation and proof the former writer stopped. Resolve uncertainty first.
Reconcile tasks, live workers, holds and recipients, then follow
[Primary rollover](../launch/reference.md#primary-rollover) before resuming work.

## Opt-in retrospective

Runs only when the user explicitly asks for a retrospective, standalone or alongside wrap-up. Never run it
automatically at wrap-up, consolidation or hygiene, and never add a standing end-of-day ceremony. On a standalone
retrospective request (not ordinary or combined wrap-up), root `AGENTS.md` routes here before `set-up`, startup reads,
routine orientation and due-work processing while retaining ownership, privacy and independently owed delivery/report
checks (§ Look before you speak); skip `wrap-up` steps 1–10 (vault reconciliation, archiving, consolidation, log
folding, self-audit, `wrap-up` logging/commits) and `hygiene`, and make no edits to `local/` or core without explicit
user approval.

1. **Authorized listed conversations only:** evaluate only the conversations, session ids, task records or transcript
   paths the user explicitly lists and authorizes for this retrospective. Never scan, glob or enumerate harness
   transcript directories, unlisted sessions or unmentioned task folders to discover conversations automatically, and
   do not pull unlisted records or sessions (including any independently owed delivery checked at turn start) into the
   retrospective: reading unrequested transcripts violates conversation scope and leaks private context. When the user
   asks for a retrospective without naming which conversations are authorized, ask them to list the specific
   conversations before reading any conversation, transcript or unrelated record.
2. **Keep it distinct from housekeeping and routine filing:** a retrospective evaluates actual conversations against
   actual user-visible outcomes to decide what should change. Leave context-bloat trimming, startup pruning and
   MCP/hook/config audits to `hygiene`, and leave routine closed-task note filing and log folding to `consolidate`.
3. **Compare conversations against actual outcomes:** for each authorized conversation, read the conversation evidence
   and verify the actual user-visible outcome (commits, pull requests, deployed state, delivered replies or verified
   task record outcomes; observed facts beat claims in prose). Identify concrete moments where a different brief,
   action, guide, rule or habit would have improved the user-visible outcome, or where effort was wasted.
4. **Propose changes; edit nothing unasked:** present concise, evidence-backed proposals citing each authorized
   conversation and its observed outcome, and name the smallest home for each change (`local/Laima/user.md`, a project
   note, an open follow-up task, or a core change routed through `authoring` once approved). Make no file edits without
   the user's explicit approval.

Done when every authorized listed conversation has been checked against its observed outcome, no unlisted conversation
was discovered or pulled into the retrospective, no routine setup, orientation, due-work processing or end-of-day
housekeeping ran on a standalone request, and concrete proposals wait for the user's decision.
