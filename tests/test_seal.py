import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_seal_matches_tree() -> None:
    result = subprocess.run(
        ["uv", "run", "python", "scripts/check_seal.py"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_one_byte_edit_fails_seal(tmp_path: Path) -> None:
    grade = ROOT / "src" / "buy_side_intake" / "grade.py"
    original = grade.read_bytes()
    try:
        grade.write_bytes(original + b"\n")
        result = subprocess.run(
            ["uv", "run", "python", "scripts/check_seal.py"],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        assert result.returncode != 0
    finally:
        grade.write_bytes(original)
