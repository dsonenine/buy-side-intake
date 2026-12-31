import subprocess
from pathlib import Path

from buy_side_intake.visibility import PROMPT

ROOT = Path(__file__).resolve().parents[1]


def _lint(*paths: Path) -> subprocess.CompletedProcess[str]:
    command = ["uv", "run", "python", "scripts/lint_money.py", *[str(path) for path in paths]]
    return subprocess.run(
        command,
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )


def _canonical_teasers() -> list[Path]:
    teasers: list[Path] = []
    for split in ("train", "heldout"):
        teasers.extend(sorted((ROOT / "data" / split).glob(f"{split}-[0-9][0-9][0-9].txt")))
    return teasers


def test_default_lint_covers_prompt_pack_and_teasers() -> None:
    result = subprocess.run(
        ["uv", "run", "python", "scripts/lint_money.py"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "firm-pack.json" in result.stdout
    assert "prompt" in result.stdout
    assert "train-001.txt" in result.stdout
    assert "heldout-001.txt" in result.stdout
    assert result.stdout.count(".txt:") == 144


def test_prompt_pack_and_teasers_have_zero_money_hits(tmp_path: Path) -> None:
    prompt_path = tmp_path / "prompt.txt"
    prompt_path.write_text(PROMPT, encoding="utf-8")
    paths = [prompt_path, ROOT / "data" / "firm-pack.json", *_canonical_teasers()]
    assert len(_canonical_teasers()) == 144
    result = _lint(*paths)
    assert result.returncode == 0, result.stdout + result.stderr


def test_planted_currency_fails_lint(tmp_path: Path) -> None:
    planted = tmp_path / "planted.json"
    planted.write_text('{"note":"$15"}', encoding="utf-8")
    result = _lint(planted)
    assert result.returncode != 0


def test_planted_dollar_word_fails_lint(tmp_path: Path) -> None:
    planted = tmp_path / "planted.txt"
    planted.write_text("Ask is 15 million dollars", encoding="utf-8")
    result = _lint(planted)
    assert result.returncode != 0


def test_planted_ebitda_cutoff_fails_lint(tmp_path: Path) -> None:
    planted = tmp_path / "planted.txt"
    planted.write_text("EBITDA above 2", encoding="utf-8")
    result = _lint(planted)
    assert result.returncode != 0
