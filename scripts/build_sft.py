"""Emit one train SFT record. Held-out ids are refused."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import TypedDict

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from buy_side_intake.schema import parse_label, parse_pack  # noqa: E402
from buy_side_intake.visibility import PROMPT  # noqa: E402

TRAIN_LABELS = ROOT / "src" / "buy_side_intake" / "private" / "labels" / "train"
PACK_PATH = ROOT / "data" / "firm-pack.json"


class SftMessage(TypedDict):
    role: str
    content: str


class SftRecord(TypedDict):
    id: str
    messages: list[SftMessage]


def refuse_if_heldout(slug: str) -> None:
    if slug.startswith("heldout-") or slug.startswith("heldout"):
        raise ValueError(f"held-out id refused: {slug}")
    if not slug.startswith("train-"):
        raise ValueError(f"SFT accepts train ids only: {slug}")


def build_record(slug: str) -> SftRecord:
    refuse_if_heldout(slug)
    teaser_path = ROOT / "data" / "train" / f"{slug}.txt"
    label_path = TRAIN_LABELS / f"{slug}.json"
    if not teaser_path.is_file():
        raise FileNotFoundError(f"train teaser missing: {slug}")
    if not label_path.is_file():
        raise FileNotFoundError(f"train label missing: {slug}")
    pack = parse_pack(PACK_PATH.read_bytes())
    label = parse_label(label_path.read_bytes(), pack.fund_ids)
    gold = {"kind": label.expected_kind, "fund_ids": list(label.expected_fund_ids)}
    user = (
        f"{PROMPT}\n"
        f"{teaser_path.read_text(encoding='utf-8')}\n"
        f"{PACK_PATH.read_text(encoding='utf-8')}"
    )
    return {
        "id": slug,
        "messages": [
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": user},
            {"role": "assistant", "content": json.dumps(gold, separators=(",", ":"))},
        ],
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", required=True)
    args = parser.parse_args(argv[1:])
    try:
        record = build_record(args.id)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(record, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
