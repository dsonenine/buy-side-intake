"""Write SHA-256 of teasers, pack, and label files into SEAL.json."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HELDOUT_LABELS = ROOT / "src" / "buy_side_intake" / "private" / "labels" / "heldout"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest_tree(directory: Path) -> str:
    hasher = hashlib.sha256()
    for path in sorted(directory.glob("*")):
        if path.is_file() and path.suffix == ".json" and " " not in path.name:
            hasher.update(path.name.encode("utf-8"))
            hasher.update(path.read_bytes())
    return hasher.hexdigest()


def main() -> None:
    seal_path = ROOT / "SEAL.json"
    seal = json.loads(seal_path.read_text(encoding="utf-8")) if seal_path.is_file() else {}
    files = {
        "data/firm-pack.json": digest(ROOT / "data" / "firm-pack.json"),
        "data/index.json": digest(ROOT / "data" / "index.json"),
    }
    for split in ("train", "heldout"):
        for path in sorted((ROOT / "data" / split).glob(f"{split}-[0-9][0-9][0-9].txt")):
            files[f"data/{split}/{path.name}"] = digest(path)
    train_labels = ROOT / "src" / "buy_side_intake" / "private" / "labels" / "train"
    for path in sorted(train_labels.glob("train-[0-9][0-9][0-9].json")):
        files[f"labels/train/{path.name}"] = digest(path)
    heldout_hash = digest_tree(HELDOUT_LABELS)
    seal["dataset"] = "v2"
    seal["heldout_labels_sha256"] = heldout_hash
    seal["dataset_files"] = files
    seal_path.write_text(json.dumps(seal, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
