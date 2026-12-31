# AGENTS.md

## Writing code

- Minimal try/except. Let errors propagate. Catch only for intentional retry or teardown.
- Targeted comments. Comment why, not the work process.
- Explicit over implicit. Closed unions over boolean flags.
- Parse `read.json` once at the boundary. Interior code trusts the parsed type.
- The primary reward is exactly `0.0` or `1.0`.
- Labels load on the evaluator and enter only the grading sandbox through `stage_verifier`.
- Prompts stay minimal. No role prompt. Instructions and reward match.
- This package is a taskset. The first baseline uses harness `null`.

## Running code

- Always use `uv`. Never raw `python`.
- Add dependencies to `pyproject.toml` and lock with `uv sync`.
- Commands come from `docs/PINNED.md`.
- Gold and noop pass before any model token.
- Paid Prime work stays on the personal workspace `dstape`. Check `prime wallet` before each paid stage.

## Skills

Skills live in `skills/` and are symlinked to `.claude/skills/` and `.agents/skills/`.

- `skills/evaluation` — validate, smoke, full eval
- `skills/environment-build` — taskset, grader, visibility, tests
- `skills/quality-bar` — reward, isolation, leak, and lint laws
- `skills/stage-gate` — sequential gates

## Testing

Write tests as plain functions with pytest fixtures.

## Reading order

1. `README.md`
2. `docs/PINNED.md`
3. `skills/evaluation/SKILL.md`
4. `docs/sources/` when a command needs its dated source
