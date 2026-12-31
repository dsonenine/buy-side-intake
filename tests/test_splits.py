import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_split_counts() -> None:
    train = list((ROOT / "data" / "train").glob("train-[0-9][0-9][0-9].txt"))
    heldout = list((ROOT / "data" / "heldout").glob("heldout-[0-9][0-9][0-9].txt"))
    assert len(train) == 80
    assert len(heldout) == 64
    index = json.loads((ROOT / "data" / "index.json").read_text(encoding="utf-8"))
    assert len(index) == 144
    hard = [row for row in index if row["split"] == "heldout" and row["hard"]]
    assert len(hard) >= 24
    tags = {tag for row in hard for tag in row["tags"]}
    assert {"prose_financials", "missing_figure", "size_fork", "adversarial_instruction"} <= tags
    assert all(row["tags"] for row in hard)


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
        return
    result = subprocess.run(
        ["uv", "run", "python", "scripts/count_mix.py"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_names_gate_passes_tree() -> None:
    result = subprocess.run(
        ["uv", "run", "python", "scripts/names_gate.py"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_planted_real_name_fails_gate(tmp_path: Path) -> None:
    planted = tmp_path / "planted.txt"
    planted.write_text("Offer from Harrow Ridge Capital Advisors", encoding="utf-8")
    result = subprocess.run(
        ["uv", "run", "python", "scripts/names_gate.py", str(planted)],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0


def test_heldout_labels_are_not_tracked() -> None:
    tracked = subprocess.run(
        ["git", "ls-files", "src/buy_side_intake/private/labels/heldout"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert tracked.stdout.strip() == ""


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
