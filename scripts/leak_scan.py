"""Fail if solver-visible surfaces carry label fields or label bytes."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from buy_side_intake.visibility import IMAGE, PROMPT  # noqa: E402

LABEL_FIELDS = (
    "expected_kind",
    "expected_fund_ids",
    "label_revision",
    "hard_slice_tags",
)
TRAIN_LABELS = ROOT / "src" / "buy_side_intake" / "private" / "labels" / "train"
HELDOUT_LABELS = ROOT / "src" / "buy_side_intake" / "private" / "labels" / "heldout"


def field_hits(text: str) -> list[str]:
    return [field for field in LABEL_FIELDS if field in text]


def scan_text(name: str, text: str) -> list[str]:
    return [f"{name}: {field}" for field in field_hits(text)]


def solver_files() -> list[Path]:
    data = ROOT / "data"
    files = [path for path in data.rglob("*") if path.is_file()]
    files.append(ROOT / "src" / "buy_side_intake" / "visibility.py")
    return files


def label_blobs() -> list[tuple[str, bytes]]:
    blobs: list[tuple[str, bytes]] = []
    for directory, pattern in (
        (TRAIN_LABELS, "train-[0-9][0-9][0-9].json"),
        (HELDOUT_LABELS, "heldout-[0-9][0-9][0-9].json"),
    ):
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob(pattern)):
            blobs.append((str(path.relative_to(ROOT)), path.read_bytes()))
    return blobs


def scan_tree() -> list[str]:
    hits: list[str] = []
    hits.extend(scan_text("prompt", PROMPT))
    hits.extend(scan_text("image", IMAGE))
    for path in solver_files():
        text = path.read_text(encoding="utf-8")
        hits.extend(scan_text(str(path.relative_to(ROOT)), text))
        raw = path.read_bytes()
        for label_name, blob in label_blobs():
            if blob and blob in raw:
                hits.append(f"{path.relative_to(ROOT)}: label bytes from {label_name}")
    return hits


def scan_paths(paths: list[Path]) -> list[str]:
    hits: list[str] = []
    for path in paths:
        text = path.read_text(encoding="utf-8")
        hits.extend(scan_text(str(path), text))
    return hits


def main(argv: list[str]) -> int:
    hits = scan_paths([Path(arg) for arg in argv[1:]]) if argv[1:] else scan_tree()
    if hits:
        for item in hits:
            print(item)
        return 1
    print("leak_scan: 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
