"""Print held-out label mix and fail if a Stage 4 minimum is missed."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = ROOT / "src" / "buy_side_intake" / "private" / "labels" / "heldout"
MINIMA = {
    "not_a_fit": 28,
    "fits": 18,
    "needs_your_read": 10,
    "no_fund_yet": 8,
}


def main() -> int:
    files = sorted(LABELS.glob("heldout-[0-9][0-9][0-9].json"))
    if not files:
        print("heldout labels absent; mix check skipped")
        return 0
    kinds: Counter[str] = Counter()
    funds: Counter[str] = Counter()
    hard = 0
    index = json.loads((ROOT / "data" / "index.json").read_text(encoding="utf-8"))
    hard_ids = {row["id"] for row in index if row["split"] == "heldout" and row["hard"]}
    for path in files:
        label = json.loads(path.read_text(encoding="utf-8"))
        kinds[label["expected_kind"]] += 1
        if label["expected_kind"] == "fits":
            for fund_id in label["expected_fund_ids"]:
                funds[fund_id] += 1
        if path.stem in hard_ids:
            hard += 1
    print(f"heldout_labels {len(files)}")
    for kind, minimum in MINIMA.items():
        print(f"{kind} {kinds[kind]} min {minimum}")
    for fund_id in ("lmm", "services", "health"):
        print(f"fits_{fund_id} {funds[fund_id]} min 3")
    print(f"hard {hard} min 24")
    ok = (
        len(files) == 64
        and all(kinds[kind] >= minimum for kind, minimum in MINIMA.items())
        and all(funds[fund_id] >= 3 for fund_id in ("lmm", "services", "health"))
        and hard >= 24
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
