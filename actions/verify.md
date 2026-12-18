# Verify

The owner applies `guides/verification.md` to the actual result. The receiving session checks the decisive evidence
on receipt. For changes inspect files in place. Under Git match HEAD and compare the pinned base and head:

```
git diff --name-status --no-renames <base> <head>
git diff --no-renames <base> <head>
git status --short -uall
```

Read relevant hunks. Inspect staged, unstaged and untracked changes separately; distinguish pre-existing work.
A dirty run cannot prove a clean pin. Reconcile `test_files_added` and `test_files_extended` from `actions/build.md`
against actual test, helper, fixture and selection changes, including inline changes, skips and removals. Record
both lists and verdict; return unauthorized deltas even when green.

**Done when** each claim has matching evidence. Return gaps in scope to the owner; surface others separately.
