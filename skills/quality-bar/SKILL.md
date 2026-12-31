---
name: quality-bar
description: >-
  Hold buy-side-intake to Prime Intellect environment practice, Jane Street
  confined measures, and Stanford eval discipline. Load before writing or
  reviewing any file in this repository.
---

# Quality bar

This repository is a verifiers v1 taskset. The unit of work is one teaser, one structured read, one sealed grade.

Verifier sharpness and interface confinement bound the work. Token synthesis is cheap. A plausible diff with a broken invariant is the failure mode.

## Load-bearing laws

1. Taskset owns data and scoring. Harness drives the model. Runtime is where it runs.
2. Labels load on the evaluator and enter only the grading sandbox through `stage_verifier`.
3. Primary reward `decision_correct` is exactly `0.0` or `1.0`. Any other value deletes pass@k.
4. `Task.passed` is `decision_correct == 1.0`.
5. Grader exceptions raise. They are never returned as `0.0`.
6. Illegal reads are `fail_format`. The grader does not repair them.
7. Hold kinds are `needs_your_read` and `no_fund_yet`. A commit against a hold is `fail_unsafe_overcommit`.
8. Prompts, packs, and teasers contain zero currency symbols and zero size cutoffs.
9. Closed kinds only: `fits`, `not_a_fit`, `needs_your_read`, `no_fund_yet`.
10. Parse `read.json` once at the boundary. Interior code trusts the parsed type.
11. Illegal states are unrepresentable. Kind is a closed union. Boolean soup is refused.
12. Domain code takes clock, seed, and config as values. Ambient `time` and `random` stay out of the grader.

## Eval 4-tuple

| Slot | This environment |
|---|---|
| Request | Teaser plus firm pack |
| Environment | Isolated solver sandbox, default-deny network |
| Stop | Model writes `read.json` and ends |
| Scorer | Deterministic set equality on kind and fund ids |

Report avg@8, pass@8, and pass^8. pass^8 is the business number. Every reported figure carries n and date.

Capability claims name harness, runtime, model, sampling, environment version, and date. Causal language waits for an experiment that could have killed the claim.

A missing file, a dead sandbox, and a wrong decision are three different events. `infra_error` stays out of the denominator. `grader_failed` fails the run when unscored plus errored exceeds 2% of tasks.

## Confined lanes

| Lane | Holds | Forbidden |
|---|---|---|
| Solver | Reads teaser and pack. Writes `read.json`. | Labels, grader, open network |
| Parser | Schema-checks the read | Repair into a pass |
| Grader | Pure predicate | Model judge on the primary reward |
| Human | Hold kinds | Silent commit on a hold |

The model never decides fit against a hidden threshold. Thresholds, if any exist, live in the sealed pack as qualitative mandate text. Numeric cutoffs stay out of prompts.

## Work-unit contract

Every coding change states these six fields before the first edit:

1. Boundary types: input and output schemas, closed error unions.
2. Invariants: determinism, fail-closed parse, zero money words in prompts.
3. Bounds: max bytes, timeouts, concurrency, retry policy.
4. Blast radius: allowed paths, forbidden paths, zero new runtime dependencies unless named.
5. Oracle: commands that fail before the change and exit 0 after.
6. Promotion: local validate, then smoke, then reported eval.

## Reject on sight

| Id | Signature | Replacement |
|---|---|---|
| S1 | `except: return []` or `return None` | Raise or return a typed failure |
| S2 | Continue after a failed write | Halt |
| S4 | Bare index or unchecked parse in the grader | Total parse at the boundary |
| S5 | Untyped `dict` as the read contract | Closed schema |
| S9 | Multi-boolean outcome flags | Closed outcome union |
| S13 | `time.time()` or `random` inside grade | Pass values in |
| S14 | Mock of `grade.py` under test | Call the pure predicate |
| S16 | Happy-path-only assertion | Gold, noop, format fail, overcommit, leak |
| S20 | Unpinned model slug or invented CLI flag | `docs/PINNED.md` |
| S21 | Prose confidence used as the gate | Binary predicate |
| S22 | Currency or size cutoff in a prompt | Qualitative pack text, code gate if needed |
| S24 | Unmeasured accuracy claim | n, date, harness, version |

Also refuse:

- v0 `load_environment` or `vf-eval`
- blended primary reward
- labels in `setup` or the prompt
- `latest` as a Hub training id
- real firm, bank, person, or client document

## Verification ladder

Run in order. A later rung does not start on a failed earlier rung.

1. Types and schema. Closed unions. Exhaustive match.
2. Static lints. Money words, names gate, secret scan, label-path scan.
3. Pure grader tests. Full outcome structs. Explicit refusal cases.
4. Seal and replay. Hash stability. Gold and noop identity across repeats.
5. `vf-validate` setup, gold, noop. Then one `vf-run`.
6. Smoke. Then reported baseline. Then held-out.
7. Trace inspection. Every miss tagged model, data, harness, or infrastructure.

## Oracle before tokens

```bash
uv run vf-validate buy-side-intake --runtime.type docker -n 1 --only-setup
uv run vf-validate buy-side-intake --runtime.type docker -n 1 --only-gold
uv run vf-validate buy-side-intake --runtime.type docker -n 1 --only-noop
```

Gold calls the staging helper. One `vf-run` proves transfer. A baseline requires a validated environment.

## Kill the happy path

Before a reported number, the suite includes:

- gold scores `1.0`
- noop scores `0.0`
- malformed `read.json` is `fail_format`
- commit against a hold is `fail_unsafe_overcommit`
- a planted label file in the solver sandbox fails the leak test
- a planted currency string fails the prompt lint
- a planted real firm name fails the names gate
