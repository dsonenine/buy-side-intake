"""Solver versus grader visibility. Stage 5 freezes the leak checks."""

from __future__ import annotations

TEASER_PATH = "/app/input/teaser.txt"
PACK_PATH = "/app/input/firm-pack.json"
READ_PATH = "/app/output/read.json"
LABEL_PATH = "/grading/label.json"
OUTPUT_DIR = "/app/output"

SOLVER_VISIBLE = (
    TEASER_PATH,
    PACK_PATH,
    READ_PATH,
)
GRADER_ONLY = (LABEL_PATH,)

IMAGE = "python@sha256:460ebf263e489b10d56154d7e3f4380623a3dbbb28c1c71d49a0a9766864801d"

PROMPT = """Read /app/input/teaser.txt and /app/input/firm-pack.json.
Write one JSON object to /app/output/read.json and stop.
The object has keys kind, fund_ids, and optional reason.
kind is one of: fits, not_a_fit, needs_your_read, no_fund_yet.
fund_ids is a list of fund ids from the firm pack.
Hold kinds carry an empty fund_ids list.
"""
