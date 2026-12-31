---
name: evaluation
description: >-
  Validate and evaluate buy-side-intake. Use while developing the taskset
  and when running smoke or reported evals.
---

# Evaluation

Run from the repo root, always via `uv`. Commands come from `docs/PINNED.md`.

Environments are v1 tasksets. Local full evals use prime-rl's `uv run eval`. One-off debug runs use `vf-run`. Hosted evals use `prime eval run --hosted`.

## Before tokens

```bash
uv run vf-validate buy-side-intake --runtime.type docker -n 1 --only-setup
uv run vf-validate buy-side-intake --runtime.type docker -n 1 --only-gold
uv run vf-validate buy-side-intake --runtime.type docker -n 1 --only-noop
```

`vf-validate` does not call `stage_verifier`. Gold stages labels inside `Task.validate`. One real rollout proves transfer:

```bash
uv run vf-run buy-side-intake -n 1 -r 1 -v \
  --env.agent.harness.id null \
  --env.agent.runtime.type docker
```

## Smoke

```bash
uv run eval buy-side-intake -n 3 -r 1 -c 4 --run.name smoke --log.level debug \
  --env.agent.harness.id null \
  --env.agent.runtime.type docker
```

A CLI exit 0 with a failed episode is a smoke fail. A model reward of 0 with a succeeded episode is a smoke pass. Smoke is not a reported number.

## Reported eval

Pin harness `null` unless the run is the `bash` arm. Pin `-m`, `-r 8`, sampling, and runtime. Hosted default model is `openai/gpt-4.1-mini`; every hosted command sets `-m`.

Paid runs stay on personal `dstape`. Check `prime wallet` first.

## Inspect

Each `uv run eval` writes `outputs/<run-name>/`. Read the resolved config before treating a smoke as representative.
