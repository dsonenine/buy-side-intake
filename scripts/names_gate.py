"""Refuse real sponsor, bank, and person names from prior private work."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DENY = (
    "HIG",
    "Tallvine",
    "Harrow Ridge",
    "Keystone",
    "Luca Netz",
    "Goldman",
    "BizBuySell",
    "BizQuest",
    "DealStream",
    "Sunbelt",
    "Transworld",
)
SCAN = (
    ROOT / "data",
    ROOT / "docs",
    ROOT / "README.md",
    ROOT / "sft",
)


def files() -> list[Path]:
    found: list[Path] = []
    for item in SCAN:
        if item.is_file():
            found.append(item)
        elif item.is_dir():
            found.extend(path for path in item.rglob("*") if path.is_file())
    return found


def hits(text: str) -> list[str]:
    found: list[str] = []
    for name in DENY:
        if re.search(rf"\b{re.escape(name)}\b", text, re.IGNORECASE):
            found.append(name)
    return found


def main(argv: list[str]) -> int:
    paths = [Path(arg) for arg in argv[1:]] or files()
    failed = False
    for path in paths:
        found = hits(path.read_text(encoding="utf-8", errors="ignore"))
        if found:
            failed = True
            print(f"{path}: {', '.join(found)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
