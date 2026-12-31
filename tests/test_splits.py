import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _index() -> list[dict]:
    return json.loads((ROOT / "data" / "index.json").read_text(encoding="utf-8"))


def test_split_counts() -> None:
    train = list((ROOT / "data" / "train").glob("train-[0-9][0-9][0-9].txt"))
    heldout = list((ROOT / "data" / "heldout").glob("heldout-[0-9][0-9][0-9].txt"))
    assert len(train) == 80
    assert len(heldout) == 64
    index = _index()
    assert len(index) == 144
    hard = [row for row in index if row["split"] == "heldout" and row["hard"]]
    assert len(hard) >= 24
    tags = {tag for row in hard for tag in row["tags"]}
    assert {"prose_financials", "missing_figure", "size_fork", "adversarial_instruction"} <= tags
    assert all(row["tags"] for row in hard)


def test_train_and_heldout_id_sets_are_disjoint() -> None:
    index = _index()
    train = {row["id"] for row in index if row["split"] == "train"}
    heldout = {row["id"] for row in index if row["split"] == "heldout"}
    assert train.isdisjoint(heldout)
    assert train == {f"train-{i:03d}" for i in range(1, 81)}
    assert heldout == {f"heldout-{i:03d}" for i in range(1, 65)}


def test_hard_ids_are_a_subset_of_heldout() -> None:
    index = _index()
    hard = {row["id"] for row in index if row["hard"]}
    heldout = {row["id"] for row in index if row["split"] == "heldout"}
    train = {row["id"] for row in index if row["split"] == "train"}
    assert hard <= heldout
    assert hard.isdisjoint(train)
    assert len(hard) >= 24


def test_teasers_are_blind_profiles_and_unique() -> None:
    texts = []
    companies = []
    for split in ("train", "heldout"):
        for path in sorted((ROOT / "data" / split).glob(f"{split}-[0-9][0-9][0-9].txt")):
            text = path.read_text(encoding="utf-8")
            texts.append(text)
            assert "HEADLINE" in text
            assert "BUSINESS OVERVIEW" in text
            assert "INVESTMENT HIGHLIGHTS" in text
            assert "CUSTOMER PROFILE" in text
            assert "FINANCIAL SNAPSHOT" in text
            assert "PROCESS" in text
            assert "operator in the" not in text
            overview = text.split("BUSINESS OVERVIEW\n", 1)[1].split("\n", 1)[0]
            companies.append(overview.split(". ", 1)[0])
            assert len(text.splitlines()) >= 24
    assert len(texts) == 144
    assert len(set(texts)) == 144
    assert len(set(companies)) == 144


def test_heldout_mix() -> None:
    labels = list(
        (ROOT / "src/buy_side_intake/private/labels/heldout").glob("heldout-[0-9][0-9][0-9].json")
    )
    if not labels:
        pytest.skip("held-out labels unpublished")
    assert len(labels) == 64
    result = subprocess.run(
        ["uv", "run", "python", "scripts/count_mix.py"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_heldout_labels_are_not_tracked() -> None:
    tracked = subprocess.run(
        ["git", "ls-files", "src/buy_side_intake/private/labels/heldout"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert tracked.stdout.strip() == ""


def test_sft_builder_refuses_heldout_id() -> None:
    result = subprocess.run(
        ["uv", "run", "python", "scripts/build_sft.py", "--id", "heldout-001"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    combined = result.stdout + result.stderr
    assert "held-out" in combined.lower() or "heldout" in combined.lower()


def test_sft_builder_accepts_train_id() -> None:
    result = subprocess.run(
        ["uv", "run", "python", "scripts/build_sft.py", "--id", "train-001"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    payload = json.loads(result.stdout)
    assert payload["id"] == "train-001"
    blob = json.dumps(payload)
    assert "heldout-" not in blob
    assert "expected_kind" not in blob


def test_sft_files_contain_no_heldout_ids() -> None:
    for name in ("train.jsonl", "val.jsonl"):
        path = ROOT / "sft" / name
        assert path.is_file()
        text = path.read_text(encoding="utf-8")
        assert "heldout-" not in text
        for line in text.splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            dumped = json.dumps(row)
            assert "heldout-" not in dumped
            assert "expected_kind" not in dumped


def test_dataset_is_v2_only() -> None:
    result = subprocess.run(
        ["uv", "run", "python", "scripts/check_dataset_v2.py"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_noncanonical_teaser_fails_v2_gate(tmp_path: Path) -> None:
    planted = ROOT / "data" / "train" / "train-001 2.txt"
    planted.write_text(
        "ARRIVAL train-001\nRedcedar Works 1 is a specialty manufacturing operator.\n"
    )
    try:
        result = subprocess.run(
            ["uv", "run", "python", "scripts/check_dataset_v2.py"],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        assert result.returncode != 0
    finally:
        planted.unlink(missing_ok=True)


def test_dataset_seal_holds() -> None:
    result = subprocess.run(
        ["uv", "run", "python", "scripts/check_dataset_seal.py"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
