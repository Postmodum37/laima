# Code search

Arises when a map, a cause or a change depends on finding every place code does something: each call, definition,
construction or use of a symbol. Choose the tool by what makes two hits the same thing, and claim only what the
search covered.

- **Text search** (`rg`, `grep`) matches characters on a line. Use it for names, strings, config keys, prose and
  any file type, and as the wide sweep the other two are checked against. It also hits comments, strings and docs,
  and misses a construct split across lines or written another way.
- **Syntax search** (`ast-grep` or another parser-backed matcher) matches code shape in one language: a call with
  these arguments, a tag with this attribute, a definition of this form, across line breaks and formatting, skipping
  comments and strings. It knows a name only as written.
- **Identity tools** (a compiler, language server, IDE index or code graph) resolve what a name refers to through
  imports, aliases, qualified names, overloads, re-exports and inferred types. Use one when the question is every
  use of this symbol, or a rename. They see only the code they index or build.

## Where each misses

A syntax search reads only files it recognises as the language: extensionless scripts, hidden or ignored folders and
code embedded in another file (a heredoc, a Markdown fence, a template) are skipped unless named. A pattern names one
spelling, so an alias, a qualified name, a wrapper, a spread or another form of the same construct does not match,
and a pattern that does not parse can match nothing without an error. An identity index can lag edits, merge
same-named symbols, or leave out generated code, reflection, string dispatch and other repositories.

Before trusting a structural pattern, run it on a small disposable control holding a real match, the same text in a
comment and in a string, a multi-line form and an aliased or qualified one, and see which it finds. On the real code,
compare its hits with a text sweep and explain each difference.

## Rewrites

Preview a structural rewrite and read the diff before applying it, on a reviewed branch or a disposable copy. A
rewrite can report success while producing invalid code, emptying an unmatched placeholder or reflowing formatting,
so the project's formatter, compiler and tests decide whether it holds. Renaming a symbol across files is an identity
job: use the language's rename refactor.

## What to claim

Report the tool and version that ran, the pattern, language, paths and what was excluded. No match means this pattern
found nothing in the files searched, not that the code is absent, and an exit status alone does not tell no match
from a skipped file or a failed parse. A bare tool name can resolve to another binary or version than the installed
one (the harness adapter names known cases), so confirm which one ran before quoting a result.
