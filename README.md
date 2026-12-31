# buy-side-intake

Synthetic buy-side intake. One invented teaser and a firm pack go in. The model writes one structured read: `fits`, `not_a_fit`, `needs_your_read`, or `no_fund_yet`, plus `fund_ids`. A sealed grader scores that read. The solver never sees the label.

This is a verifiers v1 taskset. Isolated scoring. Binary primary reward. Held-out is the number that counts after training.

The tree contains no real firm, teaser, person, or client document.

## Taskset

- **Source:** synthetic teasers and an invented firm pack
- **Size:** 80 train, 64 held-out
- **Prompting:** task contract only. No role prompt.
- **Harness:** `null` for the first baseline. `bash` reported apart.
- **Runtime:** `docker` local, `prime` published
- **Scoring:** `isolated`
- **Reward:** `1.0` iff `kind` and the `fund_ids` set match the sealed label

Hold kinds are `needs_your_read` and `no_fund_yet`. A commit against a hold is recorded apart from a wrong commit.

## Visibility

| Artifact | Solver | Grader | Why |
|---|---|---|---|
| Teaser | yes | yes | The request |
| Firm pack | yes | yes | The mandate |
| Prompt | yes | no | Task contract only |
| `read.json` | write | read | The decision |
| Labels | never | `stage_verifier` only | Isolated grade |

## Install

```bash
uv sync
uv pip install -e .
uv run pytest tests
```

Python 3.11. The pin is in `docs/PINNED.md`.

## Status

The package installs and exports `BuySideIntakeTaskset`. `split=train` loads 80. `split=heldout` loads 64. Labels enter only the grading sandbox. Reported numbers land in later commits.

## Evaluation

Commands below are the pinned path. They run after Stage 7 is green.

```bash
uv run vf-validate buy-side-intake --runtime.type docker -n 1 --only-setup
uv run vf-validate buy-side-intake --runtime.type docker -n 1 --only-gold
uv run vf-validate buy-side-intake --runtime.type docker -n 1 --only-noop
uv run vf-run buy-side-intake -n 1 -r 1 -v --env.agent.harness.id null --env.agent.runtime.type docker
uv run eval buy-side-intake -n 3 -r 1 -c 4 --run.name smoke --log.level debug --env.agent.harness.id null --env.agent.runtime.type docker
```

Gold and noop pass before any model token. Smoke is 3 tasks, 1 rollout, and is not a reported number. Full evals use `group_size=8`. See [`skills/evaluation/SKILL.md`](skills/evaluation/SKILL.md).

## Layout

```
README.md
AGENTS.md
LICENSE
pyproject.toml
src/buy_side_intake/     taskset package; labels under private/
data/                    agent-visible teasers and firm pack
configs/                 smoke, baseline, held-out, SFT, RL
docs/PINNED.md           live pin
docs/sources/            dated captures
skills/                  evaluation and environment workflows
```

## Changelog

- 2026-12-31: Wire the v1 taskset. Train loads 80. Held-out loads 64. Labels stay off the solver.
- 2026-12-31: Replace dataset v1 with v2 blind-profile teasers from the sector matrix. Held-out labels stay unpublished.
- 2026-12-31: Seal 80 train and 64 held-out synthetic teasers. Held-out labels stay unpublished.
- 2026-12-30: Freeze the read contract, firm pack, binary grader, and scoring seal.
- 2026-12-30: Scaffold the v1 package, layout, and install oracle.
- 2026-12-30: Pin CLI, models, harness, runtime, sampling, and live-doc corrections. Hub owner `dstape`.
