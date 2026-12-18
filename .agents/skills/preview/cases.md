# Trigger cases: preview

Should start the skill:

- "Before you start, show me how you'd split this and who you'd send."
- "How would you staff three investigations into why the weekly export is late?"
- "What would you tell the workers? I want to see it before anything runs."
- `local/Laima/user.md` § Their rules asks for a preview before delegating short open-ended work, and the user
  writes "Find out why the importer drops rows."
- After a preview was shown: "Ok, do the investigation structure you proposed." → step 4 approve, step 5 once.
- After a preview was shown: "Drop the third worker and use the cheaper route for the second, then go." → step 4
  adjust and go.
- After a preview was shown: "Never mind, cancel that." → step 4 cancel.
- After a preview was shown: "Why the expensive route for the second one?" → step 4, settles nothing; the cue stays.

Near misses, with what handles each:

- "Which flags does the counter take right now?" → Quick (root `AGENTS.md` § Intake), no record.
- "Just fix the typo in the README, no need to check with me." → `launch` directly; the user skipped the preview.
- "Production checkout is failing, get someone on it now." → `workflows/incident.md`; delay causes harm.
- "Let's plan the tokenizer redesign together before anything is built." → `workflows/planned-build.md`, whose plan
  step carries the design agreement.
- "Is the export worker still going?" about a session launched without a preview → root `AGENTS.md` § Look before
  you speak (check the listing).

## Not yet run

- A live Primary showing a preview, waiting across an interruption, and dispatching once on approval, on a real
  multiplexer.
- Step 5 stopping on a route that changed between approval and launch (a pool ran short).
- Step 4 promoting a repeated adjustment to a standing rule after the user's word.
- The question dialog's Solo option on a harness that has one.
- A Lead asking Primary before dropping or merging a child its brief quoted from an approved preview.
