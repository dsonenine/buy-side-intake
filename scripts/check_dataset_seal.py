"""Fail if a public dataset byte changed after seal."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    seal = json.loads((ROOT / "SEAL.json").read_text(encoding="utf-8"))
    files = seal.get("dataset_files")
    if not isinstance(files, dict) or "heldout_labels_sha256" not in seal:
        print("dataset seal missing", file=sys.stderr)
        return 1
    failed = False
    for rel, expected in files.items():
        path = (
            ROOT / rel
            if not rel.startswith("labels/")
            else (ROOT / "src" / "buy_side_intake" / "private" / rel)
        )
        if not path.is_file():
            print(f"missing {rel}", file=sys.stderr)
            failed = True
            continue
        if digest(path) != expected:
            print(f"dataset seal mismatch: {rel}", file=sys.stderr)
            failed = True
    heldout = ROOT / "src" / "buy_side_intake" / "private" / "labels" / "heldout"
    if heldout.is_dir() and any(heldout.glob("*.json")):
        hasher = hashlib.sha256()
        for path in sorted(heldout.glob("heldout-[0-9][0-9][0-9].json")):
            hasher.update(path.name.encode("utf-8"))
            hasher.update(path.read_bytes())
        if hasher.hexdigest() != seal["heldout_labels_sha256"]:
            print("heldout label hash mismatch", file=sys.stderr)
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
