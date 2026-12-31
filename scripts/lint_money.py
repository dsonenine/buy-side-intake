"""Fail if a solver-visible file contains currency or size-cutoff language."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from buy_side_intake.visibility import PROMPT  # noqa: E402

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


def default_targets() -> list[tuple[str, str]]:
    targets = [("prompt", PROMPT)]
    pack = ROOT / "data" / "firm-pack.json"
    targets.append((str(pack.relative_to(ROOT)), pack.read_text(encoding="utf-8")))
    for split in ("train", "heldout"):
        for path in sorted((ROOT / "data" / split).glob(f"{split}-[0-9][0-9][0-9].txt")):
            targets.append((str(path.relative_to(ROOT)), path.read_text(encoding="utf-8")))
    return targets


def report(name: str, text: str) -> bool:
    found = hits(text)
    print(f"{name}: {len(found)}")
    for item in found:
        print(f"  {item}")
    return bool(found)


def main(argv: list[str]) -> int:
    failed = False
    if argv[1:]:
        for arg in argv[1:]:
            path = Path(arg)
            failed = report(str(path), path.read_text(encoding="utf-8")) or failed
    else:
        for name, text in default_targets():
            failed = report(name, text) or failed
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
