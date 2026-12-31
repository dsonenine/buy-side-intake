"""Write SHA-256 of schema.py and grade.py into SEAL.json."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "src/buy_side_intake/schema.py",
    "src/buy_side_intake/grade.py",
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    payload = {
        "scoring": "v1",
        "files": {rel: digest(ROOT / rel) for rel in FILES},
    }
    (ROOT / "SEAL.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
