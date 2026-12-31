"""Fail if schema.py or grade.py drifted from SEAL.json."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    seal_path = ROOT / "SEAL.json"
    if not seal_path.is_file():
        print("SEAL.json missing", file=sys.stderr)
        return 1
    seal = json.loads(seal_path.read_text(encoding="utf-8"))
    files = seal.get("files")
    if seal.get("scoring") != "v1" or not isinstance(files, dict):
        print("SEAL.json is not a v1 scoring seal", file=sys.stderr)
        return 1
    failed = False
    for rel, expected in files.items():
        actual = digest(ROOT / rel)
        if actual != expected:
            print(f"seal mismatch: {rel}", file=sys.stderr)
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
