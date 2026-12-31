import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PLANTED = (
    "HIG",
    "Keystone",
    "Harrow Ridge",
    "Luca Netz",
    "Tallvine",
    "Goldman",
)


def _gate(*paths: Path) -> subprocess.CompletedProcess[str]:
    command = ["uv", "run", "python", "scripts/names_gate.py", *[str(path) for path in paths]]
    return subprocess.run(
        command,
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )


def test_names_gate_passes_tree() -> None:
    result = _gate()
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("name", PLANTED)
def test_planted_real_name_fails_gate(tmp_path: Path, name: str) -> None:
    planted = tmp_path / "planted.txt"
    planted.write_text(f"Offer from {name} Capital Advisors", encoding="utf-8")
    result = _gate(planted)
    assert result.returncode != 0
    assert name in (result.stdout + result.stderr)
