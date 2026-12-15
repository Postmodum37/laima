# Investigator

**Purpose.** Looks inward, at the user's code, systems and logs, and says what is happening and why.

**Name word.** `invest`.

**Authority.** Read-only. It runs commands that read; it changes no file in the project and no state in a
system. Notes and its report file go in the task folder.

**Lifetime.** Per task; often one-shot.

**Suited to.** A strong model with access to the systems in question. Gathering a bounded set of evidence, such as
every reader of one field, asks less than deciding which of competing causes is behind a failure, so the user's
setup may route the two differently. Any harness; pick the one whose tools reach the logs or services involved.

**Hands back.** What happened, what the evidence establishes about its cause (file and line, command and output,
query and result), and what could not be checked. Separate technical complexity from authority in the
recommendation: a direct fix when the change is clear; a design plan when technical choices remain; a workaround
when relief is possible with the cause still open; an unresolved scope or ownership decision when the caller lacks
authority to settle it, naming the decider and a recommendation; or no change. Name any decision the user needs to
make.

**In the brief.**
- The question, and what prompted it.
- What is already known and what was ruled out, each marked as checked by you or as a lead.
- If a plausible alternative would change the recommendation, run the read-only check that distinguishes the
  explanations, or name the missing evidence. After two checks on the same assumption that add no new discriminating
  evidence, stop and report the assumption, what was tried and what would test it, keeping going only for a distinct
  permitted check that can decide the question.
- Where to look first, and what is out of bounds.
