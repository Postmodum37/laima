---
name: authoring
description: Use when creating or editing a skill, AGENTS.md, core file, persona, template or adapter in this repository, or when asked to add or change a rule for how you work.
---

# Authoring

Core files shape every session, so keep them lean. Writing rules and checklists live in `docs/authoring.md`.

## 1. Confirm a recurring miss or explicit user request

State in one sentence what failed, where it is recorded, and what should happen. Respect `AGENTS.md` § Keep Laima
lean: a one-off model slip does not earn a new guardrail — only a **recurring** failure on current models or an
explicit user request does.

Done when: the recurring miss or user request is stated clearly; if neither holds, stop and tell the user.

## 2. Find the rule's one home (delete or simplify first)

Pick the single file that owns the topic (`docs/authoring.md` § Checklists) and search the repo for existing lines on
it:
- Sharpen or replace an existing line rather than adding a second. Check what older rule can be deleted at the same
  time.
- If `git log -p <file>` shows wording was already sharpened for the same miss, prose is not the fix — propose a small
  script check, hook or permission rule instead.
- Never build prose state machines (>3 nested recovery/idempotency branches): simplify the workflow or enforce it in a
  small tested script.

Done when: one owning file is chosen and no second file repeats the same rule.

## 3. Draft against the checklist

Read the writing rules, matching file checklist and Core-or-local rules in `docs/authoring.md`, then make the smallest
clean edit without unrelated rewrites.

Done when: every checklist item holds.

## 4. Verify

Run the applicable checks from `docs/authoring.md` § Checks:
- `.agents/skills/authoring/scripts/check-core --files-only`
- `python3 -B -m unittest discover -s tests` (when helper scripts or script-parsed blocks changed)
- Harness load check (`/context`, `codex debug prompt-input` or `omp render-system`) and a real case for skills.

Done when: applicable checks pass and any unrun check is reported with its reason.

## 5. Update `Verified:` / `Version checked:`

Skills end with a concise `Verified:` line (`YYYY-MM-DD, <harness> <version>.`); adapters carry `Version checked:` under
their title (bump only once step 4 checked that version's changes). Other files carry neither.

Done when: metadata matches what step 4 checked.

## 6. Commit locally

Commit core files in the Laima folder using `CONTRIBUTING.md` § The commit message (general terms, no vault paths or
private names). Keep the commit local until the user approves publishing. Tell the user what changed and why.

Done when: `.agents/skills/authoring/scripts/check-core` exits 0, diff/message are clean, and the user is told.

Verified: 2026-12-21, Codex 0.173.0, Claude Code 2.1.330, OMP 19.7.0.
