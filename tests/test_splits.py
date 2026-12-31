from pathlib import Path


def test_split_directories_exist() -> None:
    root = Path(__file__).resolve().parents[1]
    assert (root / "data" / "train").is_dir()
    assert (root / "data" / "heldout").is_dir()
