# Recipe: regulated decision environment

Copy this procedure into another verifiers v1 taskset.

1. Taskset owns data and scoring. Harness drives the model. Runtime is where it runs.
2. Publish a visibility table. Labels stay off the solver.
3. Stage private files only in `stage_verifier`, loaded with `importlib.resources`.
4. Primary reward is binary so pass@k stays live.
5. Hold kinds are explicit. A commit against a hold is reported apart.
6. Gold and noop pass before any model token.
7. Seal scoring files. A scoring change bumps the environment version.
8. Held-out runs before training. Held-out is the number that counts after the update.
9. Every miss is tagged model, data, harness, or infrastructure.

This package is the worked example. Commands live in `docs/PINNED.md`.
