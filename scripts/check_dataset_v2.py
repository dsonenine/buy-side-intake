"""Fail closed unless the live tree is dataset v2 and only v2."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANON_TEASER = re.compile(r"^(train|heldout)-\d{3}\.txt$")
CANON_LABEL = re.compile(r"^(train|heldout)-\d{3}\.json$")
V1_MARKERS = (
    "Redcedar Works",
    "Westmere Offer",
    "Hard Slice",
    "Uncovered Book",
    "Keel Industrial",
    "ARRIVAL train-",
    "ARRIVAL heldout-",
    "operator in the",
)


def extras(directory: Path, pattern: re.Pattern[str], suffix: str) -> list[str]:
    found: list[str] = []
    if not directory.is_dir():
        return found
    for path in directory.iterdir():
        if path.name == ".gitkeep":
            continue
        if path.suffix != suffix:
            continue
        if not pattern.match(path.name):
            found.append(str(path.relative_to(ROOT)))
    return found


def main() -> int:
    failed = False
    seal = json.loads((ROOT / "SEAL.json").read_text(encoding="utf-8"))
    if seal.get("dataset") != "v2":
        print(f"dataset version {seal.get('dataset')!r} is not v2", file=sys.stderr)
        failed = True

    extra_paths = []
    extra_paths.extend(extras(ROOT / "data" / "train", CANON_TEASER, ".txt"))
    extra_paths.extend(extras(ROOT / "data" / "heldout", CANON_TEASER, ".txt"))
    extra_paths.extend(
        extras(
            ROOT / "src" / "buy_side_intake" / "private" / "labels" / "train",
            CANON_LABEL,
            ".json",
        )
    )
    extra_paths.extend(
        extras(
            ROOT / "src" / "buy_side_intake" / "private" / "labels" / "heldout",
            CANON_LABEL,
            ".json",
        )
    )
    if extra_paths:
        failed = True
        for path in extra_paths:
            print(f"non-canonical dataset file: {path}", file=sys.stderr)

    teasers = []
    for split, n in (("train", 80), ("heldout", 64)):
        files = sorted((ROOT / "data" / split).glob(f"{split}-[0-9][0-9][0-9].txt"))
        if len(files) != n:
            print(f"{split} canonical count {len(files)} != {n}", file=sys.stderr)
            failed = True
        teasers.extend(files)

    for path in teasers:
        text = path.read_text(encoding="utf-8")
        if not text.startswith("PROJECT "):
            print(f"{path.name} is not a v2 blind profile", file=sys.stderr)
            failed = True
        for marker in V1_MARKERS:
            if marker in text:
                print(f"{path.name} carries v1 marker {marker!r}", file=sys.stderr)
                failed = True

    for split in ("train", "heldout"):
        label_dir = ROOT / "src" / "buy_side_intake" / "private" / "labels" / split
        if not label_dir.is_dir():
            continue
        for path in sorted(label_dir.glob(f"{split}-[0-9][0-9][0-9].json")):
            label = json.loads(path.read_text(encoding="utf-8"))
            if label.get("label_revision") != "v2":
                print(f"{path.name} label_revision is not v2", file=sys.stderr)
                failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
