from pathlib import Path

from buy_side_intake.taskset import BuySideIntakeConfig, BuySideIntakeTaskset
from buy_side_intake.visibility import LABEL_PATH, PROMPT, SOLVER_VISIBLE

ROOT = Path(__file__).resolve().parents[1]


def test_labels_live_under_private() -> None:
    labels = ROOT / "src" / "buy_side_intake" / "private" / "labels"
    assert labels.is_dir()
    assert not (ROOT / "data" / "labels").exists()


def test_prompt_carries_no_label_fields() -> None:
    assert "expected_" not in PROMPT
    assert "label_revision" not in PROMPT
    assert "hard_slice" not in PROMPT


def test_loaded_prompt_carries_no_label_fields() -> None:
    taskset = BuySideIntakeTaskset(BuySideIntakeConfig(split="train"))
    for task in taskset.load():
        prompt = task.data.prompt
        assert isinstance(prompt, str)
        assert "expected_" not in prompt
        dumped = task.data.model_dump()
        assert dumped["prompt"] == prompt


def test_solver_paths_exclude_label() -> None:
    assert LABEL_PATH not in SOLVER_VISIBLE
    assert all("label" not in path for path in SOLVER_VISIBLE)
