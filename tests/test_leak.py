from pathlib import Path


def test_labels_live_under_private() -> None:
    root = Path(__file__).resolve().parents[1]
    labels = root / "src" / "buy_side_intake" / "private" / "labels"
    assert labels.is_dir()
    assert not (root / "data" / "labels").exists()
