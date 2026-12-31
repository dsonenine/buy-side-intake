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

## Forbidden

- Label files under `data/`, solver images, prompts, or the firm pack
- Currency symbols, dollar words, or size cutoffs in prompts, packs, or teasers
- v0 `load_environment` or `vf-eval`
- A blended primary reward
- Publishing held-out labels before the Stage 10 summary exists
- A train, smoke, or eval command before Stage 7 is green
- Paid Prime work on team `onenineio`

## Touch allowlist

| Stage | Paths |
|---|---|
| 3 Contract | `src/buy_side_intake/schema.py`, `grade.py`, `taskset.py` (`passed` only), `data/firm-pack.json`, `docs/label-rules.md`, `docs/label-review-log.md`, `SEAL.json`, `scripts/check_seal.py`, `scripts/write_seal.py`, `scripts/lint_money.py`, `tests/test_schema.py`, `tests/test_grade.py`, `tests/test_seal.py`, `tests/test_money.py` |
| 4 Dataset | `data/train/`, `data/heldout/`, `src/buy_side_intake/private/labels/`, `docs/DATASET_CARD.md`, `scripts/seal_splits.py` |
| 5 Taskset | `src/buy_side_intake/taskset.py`, `visibility.py`, `tests/test_leak.py` |
| 6 Lints | `scripts/`, `tests/` |
| 7 Validate | `scripts/validate.sh`, `tests/` |
| 8 Smoke | `scripts/smoke.sh`, `configs/eval.smoke.toml` |
| 9 Baseline | `configs/eval.baseline.toml`, `runs/baseline.summary.json`, `scripts/baseline.sh` |
| 10 Held-out | `configs/eval.heldout.toml`, `runs/heldout.summary.json`, `scripts/heldout.sh` |
| 11 SFT set | `sft/` |
| 12 SFT train | `configs/sft.toml`, `scripts/train_sft.sh`, `runs/sft.summary.json` |
| 13 Attribution | `docs/`, `README.md` |
| 14 Hub | package metadata, `README.md` |
| 15 RL | `configs/rl.toml` |
| 16 Ship | `README.md`, `scripts/reproduce.sh` |

A path outside the current stage allowlist stays untouched.

## Contract freeze

`schema.py` and `grade.py` are sealed in `SEAL.json`. A scoring change after this point is `scoring-v2` and an environment version bump. Later stages add fixtures, isolation, and traces. They do not edit the v1 predicate in place.
