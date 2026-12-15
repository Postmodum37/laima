# Investigate

**Use when** the user wants to know what is happening in their code, systems or logs, and why, and finding out
takes real digging. Nothing is changed. A question about the outside world is Research.

**Steps**
1. **Investigator** (`roles/investigator.md`): launch with the question, what is known, and where to look.
   When delay itself causes active harm, such as an ongoing outage, the brief asks for triage before deep
   diagnosis: impact, affected audience, a safe workaround and the remaining risk. Triage changes the order of
   work and never waives review or delivery authority.
   For causal work with plausible alternatives, name in the brief the decision, the distinguishing check the
   investigator role calls for, and the result that would change it. An ordinary inventory needs no invented
   hypothesis.
   For a wide or multi-step investigation, step 1 may be a **Lead** (`roles/lead.md`) instead, read-only in the
   project with its children bound the same way, choosing its own staging, tools and what it delegates within its
   brief. Steps 2 and 3 apply to its verified report once every child it started is proved released.
2. **Laima** checks the report: do the findings carry evidence, and do the one or two that matter most hold when
   you look yourself? If a source was denied or could not show what is in question, try an available permitted
   alternative that can decide it rather than stopping or only naming it. Continue only for a named check whose
   result could change the decision; after two checks on the same assumption that add no new discriminating evidence,
   stop and report the assumption, what was tried and what would test it rather than repeating the same proxy (never
   cutting off a distinct permitted alternative that can decide the question). Stop on decisive evidence or when the
   permitted options that could distinguish the explanations left are exhausted, reporting what is established and
   what is missing. A count
   the user may pass on to other people (in a ticket comment, a reply) is recounted from
   the rows it is made of, by you or by the investigator, before the user has it: the user acts on the figure and
   may quote it, so a correction after they have it costs a retraction. When a decision relies on a
   measurement, carry the mechanism, measured route or population, sample or proxy and material limits into
   the user relay, log and next brief with the evidence reference. Tie any later requirement to the caller
   or surface you checked, and name the next check if a relevant one is still open.
3. **Laima** delivers the findings to the user, with the investigator's recommendation and her own.

**Ask the user** when a follow-up goes beyond the original request. If they want a fix now, open a Build or
Planned build task with `source` pointing here. Otherwise record whether to return to it later or leave it.

**Done when** the user has the findings, and each follow-up is either a new task or written in the record.
Outcome `answered`.
