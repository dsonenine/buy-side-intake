# labels

Grader-only. `stage_verifier` reads these files with `importlib.resources` and writes them into the grading sandbox. `setup` never writes them. The solver sandbox never sees this directory.

Held-out labels stay unpublished until the Stage 10 summary exists.
