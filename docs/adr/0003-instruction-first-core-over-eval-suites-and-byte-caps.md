# 0003: Lean instruction-first core over LLM eval harnesses and script byte caps

Laima keeps deterministic unit tests in `tests/` for real helper scripts, and governs instruction quality through
`AGENTS.md` § Keep Laima lean (two-strike guardrail bar, delete/simplify before adding, no prose state machines) rather
than an automated LLM replay harness, per-skill `cases.md` trigger backlogs, or script-enforced prose byte caps.

## Considered Options

- **Automated LLM eval/replay suite (`laima-eval`, `laima-replay`, `make-fixture`, scenario JSONs, `cases.md`):** ~11k
  lines of fixture/scoreboard code existed previously. Dropped because synthetic fixtures drifted from real sessions,
  burned maintenance and model budget without catching live misses, and encouraged defensive prose bloat to game rubrics.
- **Script-enforced byte ceilings / ratchet gates:** tried via `measure-context` ratchets in `laima-eval`. Dropped
  because hard byte ceilings encourage awkward compression or hiding bloat in `reference.md` instead of deleting
  unnecessary rules; lean authoring is an engineering judgment rule, not a numeric quota.

## Consequences

- Helper scripts keep fast, deterministic `unittest` coverage in `tests/`; behavioral instruction changes are verified
  by real use and `check-core` safety invariants.
- Adding guardrails requires an observed **recurring** failure on current models (or explicit user request), keeping
  startup prompts focused so models follow routing and core rules instead of drowning in edge-case bans.
