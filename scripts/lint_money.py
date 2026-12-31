"""Fail if a solver-visible file contains currency or size-cutoff language."""

from __future__ import annotations

import re
import sys
from pathlib import Path

PATTERNS = (
    re.compile(r"\$"),
    re.compile(r"\b(dollar|dollars|usd|eur|gbp)\b", re.IGNORECASE),
    re.compile(r"\b(million|billion|mm)\b", re.IGNORECASE),
    re.compile(
        r"\b(ebitda|revenue)\b.{0,24}\b(above|below|over|under)\b.{0,12}\d",
        re.IGNORECASE,
    ),
    re.compile(r"\b(above|below|over|under)\b.{0,12}\d"),
)


def hits(text: str) -> list[str]:
    found: list[str] = []
    for pattern in PATTERNS:
        found.extend(match.group(0) for match in pattern.finditer(text))
    return found


def main(argv: list[str]) -> int:
    paths = [Path(arg) for arg in argv[1:]] or [Path("data/firm-pack.json")]
    failed = False
    for path in paths:
        found = hits(path.read_text(encoding="utf-8"))
        print(f"{path}: {len(found)}")
        if found:
            failed = True
            for item in found:
                print(f"  {item}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
