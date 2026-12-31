---
name: stage-gate
description: >-
  Enforce sequential stage gates for buy-side-intake. Load before starting
  any numbered stage.
---

# Stage gate

The execution tally is the walk map. Pace is numbered order.

## Rules

1. A later stage does not start on a failed earlier gate.
2. Done-when is the only exit. A partial stage stays open.
3. The founder marks `[x]`. The agent does not.
4. A scoring, label, prompt, fixture, or split change after seal bumps the environment version and reruns every reported number.
5. Held-out baseline runs before SFT.
6. RL runs only if the gate in the tally is true. Otherwise the README records the refusal and the blocking number.
7. Commands come from `docs/PINNED.md`. An invented CLI flag is a defect.
8. Where a live doc disagrees with `SPEC.md`, the live doc is the command source. A new disagreement is written into `docs/PINNED.md` before the next stage.
9. Paid Prime work stays on the personal workspace `dstape`. Check `prime wallet` before each paid stage. Team `onenineio` is unused for this repo.

## Current pin

Read `docs/PINNED.md` before any eval, train, or Hub command.

Stage 0 done-when, confirmed 2026-12-30:

- Disk 44 GiB free
- Docker 29.10.2 boots `python:3.11-slim` and prints `1`
- Image digest recorded
- Prime CLI 0.38.0, logged in, Hub username `dstape`
- Repo interpreter 3.11.15
- Public repo https://github.com/dsonenine/buy-side-intake

Stage 1 done-when:

- Every tally command has a dated source in `docs/PINNED.md`
- A stranger can rebuild the command line from `docs/PINNED.md` alone
- SPEC disagreements are recorded with confirming URLs
