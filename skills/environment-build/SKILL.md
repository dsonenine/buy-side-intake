---
name: environment-build
description: >-
  Build and review the buy-side-intake verifiers v1 package. Load before
  writing taskset, grader, fixtures, configs, or tests.
---

# Environment build

This repository is one Hub package. Layout follows a Prime Intellect v1 environment: `README.md`, `pyproject.toml`, package source, then eval.

## Package shape

```
README.md
pyproject.toml
src/buy_side_intake/
  __init__.py
  taskset.py
  schema.py
  grade.py
  visibility.py
  private/labels/
data/
  train/
  heldout/
  firm-pack.json
configs/
tests/
```

`__all__` exports the v1 components the Hub declares on push. Install from the repo root: `uv pip install -e .`

## Visibility

| Artifact | Solver | Grader |
|---|---|---|
| Teaser | yes | yes |
| Firm pack | yes | yes |
| Prompt | yes | no |
| `read.json` | write | read |
| Labels | never | `stage_verifier` only |

Labels load with `importlib.resources`. `setup` writes only agent-visible files. `stage_verifier` writes labels into the grading sandbox after solver artifacts are restored.

## Schema

`read.json` is a closed object:

- `kind`: `fits` | `not_a_fit` | `needs_your_read` | `no_fund_yet`
- `fund_ids`: list of strings
- optional reason text, zero weight

Unknown keys fail format. Extra prose around the JSON fails format.

## Grade

`grade.py` is a pure function from parsed read plus label to outcome. No I/O. No model. No clock.

`decision_correct` is `1.0` only when kind matches and the fund-id set matches. Order and duplicates are ignored.

## Harness and runtime

First baseline: harness `null`, runtime `docker` locally and `prime` when published. Scoring `isolated`. Solver network default-deny.

Omitting harness id selects `bash`. Every command that means `null` says `null`.

## Tests that must exist before Stage 7

- schema accepts each legal kind
- schema rejects unknown kind, missing field, extra key
- grade returns each outcome in the SPEC table
- leak test: solver workspace contains no label file
- money lint: prompts, packs, teasers
- names gate: invented names only
- gold and noop hooks

## Configs

Eval, SFT, and RL configs use `env.taskset.id` and `env.agent.harness.id`. Sampling for reported evals matches `docs/PINNED.md`. Hub ids pin `@version`.
