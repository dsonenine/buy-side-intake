import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_firm_pack_has_zero_money_hits() -> None:
    result = subprocess.run(
        ["uv", "run", "python", "scripts/lint_money.py", "data/firm-pack.json"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_planted_currency_fails_lint(tmp_path: Path) -> None:
    planted = tmp_path / "planted.json"
    planted.write_text('{"note":"$15"}', encoding="utf-8")
    result = subprocess.run(
        ["uv", "run", "python", "scripts/lint_money.py", str(planted)],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
