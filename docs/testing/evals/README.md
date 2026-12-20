# Behavioral Replay Scenarios (`docs/testing/evals/`)

Portable golden scenarios executed by `docs/testing/laima-replay` inside isolated
`make-fixture` Core-Alone sandboxes (Arm A = base ref, Arm B = candidate ref or
working tree).

`docs/testing/make-fixture` excludes all of `docs/testing/`, so tested sessions
never see scenario keys or rubrics, and these files add 0 bytes to Laima startup.

## Scenario Schema

Each JSON file under `scenarios/` defines:

- `id`: unique scenario slug.
- `tier`: `canary`, `target`, or `holdout`.
- `mode`: `decision` (read-only single-turn) or `trajectory` (bounded tool-using).
- `seed`: optional `docs/testing/fixture/seeds/<name>.sh` seed (or `null`).
- `setup`: optional declarative post-fixture mutations (`gh_state`, `write_files`,
  `patch_files`).
- `touches`: core paths exercised by the scenario (if any names a `SKILL.md`, the
  blind judge adds the SkillLens axis).
- `timeout_s`: optional per-scenario per-turn timeout override in seconds
  (integer `>= 10`; defaults to `--timeout`, 240s).
- `turns`: ordered user prompt turns.
- `deterministic_checks`: hard end-state and response checks.
- `rubric`: behavioral criteria for AB/BA blind cross-family judging.

## Value-Gated Growth Policy

By default (`--growth-policy value-gated`), `laima-replay` permits positive byte
growth in `AGENTS.md`, core startup files, or skill descriptions when Arm B shows
multi-trial A/B proof (a target Red-to-Green pass, a `>= 2`-trial deterministic
improvement, or a consistent AB/BA judge win on a scenario touching the grown
files) with zero deterministic regressions, zero consistent judge losses on
touched or target scenarios, non-negative net judge score on untouched guard
canaries, and bounded median token/turn delta (`<= +15%` default). With `--rung 1`,
diffs with zero canary/holdout `touches` overlap, zero startup or skill file edits,
and `+0 B` startup budget deltas return verdict `NOT_APPLICABLE` with a coverage
proof instead of running an A/A replay. Use `--growth-policy strict` for pure
hygiene or pruning checks (forbids positive byte growth, `<= +5%` noise floor).

## Sandbox Notes

`decision` scenarios run read-only tools only. `trajectory` scenarios run with
headless bypass flags inside a throwaway `make-fixture` slot outside `$HOME`,
using copied (never symlinked) OMP auth/model files. Only run trusted local
scenarios in trajectory mode.
