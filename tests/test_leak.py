import subprocess
from pathlib import Path

from buy_side_intake.taskset import BuySideIntakeConfig, BuySideIntakeTaskset
from buy_side_intake.visibility import IMAGE, LABEL_PATH, PROMPT, SOLVER_VISIBLE

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "deliberate_leak.txt"
LABEL_FIELDS = (
    "expected_kind",
    "expected_fund_ids",
    "label_revision",
    "hard_slice_tags",
)


def _scan(*paths: Path) -> subprocess.CompletedProcess[str]:
    command = ["uv", "run", "python", "scripts/leak_scan.py", *[str(path) for path in paths]]
    return subprocess.run(
        command,
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )


def test_labels_live_under_private() -> None:
    labels = ROOT / "src" / "buy_side_intake" / "private" / "labels"
    assert labels.is_dir()
    assert not (ROOT / "data" / "labels").exists()


def test_prompt_carries_no_label_fields() -> None:
    for field in LABEL_FIELDS:
        assert field not in PROMPT
    assert "expected_" not in PROMPT


def test_loaded_prompt_carries_no_label_fields() -> None:
    taskset = BuySideIntakeTaskset(BuySideIntakeConfig(split="train"))
    for task in taskset.load():
        prompt = task.data.prompt
        assert isinstance(prompt, str)
        for field in LABEL_FIELDS:
            assert field not in prompt
        dumped = task.data.model_dump()
        assert dumped["prompt"] == prompt


def test_solver_paths_exclude_label() -> None:
    assert LABEL_PATH not in SOLVER_VISIBLE
    assert all("label" not in path for path in SOLVER_VISIBLE)


def test_pack_and_image_recipe_carry_no_label_fields() -> None:
    pack = (ROOT / "data" / "firm-pack.json").read_text(encoding="utf-8")
    recipe = (ROOT / "src" / "buy_side_intake" / "visibility.py").read_text(encoding="utf-8")
    for blob in (pack, recipe, IMAGE, PROMPT):
        for field in LABEL_FIELDS:
            assert field not in blob


def test_solver_package_data_carries_no_label_fields() -> None:
    for path in (ROOT / "data").rglob("*"):
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for field in LABEL_FIELDS:
            assert field not in text, f"{path} contains {field}"


def test_label_bytes_are_absent_from_solver_package_data() -> None:
    label_roots = (
        ROOT / "src" / "buy_side_intake" / "private" / "labels" / "train",
        ROOT / "src" / "buy_side_intake" / "private" / "labels" / "heldout",
    )
    blobs = []
    for root in label_roots:
        if not root.is_dir():
            continue
        blobs.extend(
            path.read_bytes()
            for path in sorted(root.glob("*-*[0-9][0-9][0-9].json"))
        )
    train_blobs = list(
        (ROOT / "src" / "buy_side_intake" / "private" / "labels" / "train").glob(
            "train-[0-9][0-9][0-9].json"
        )
    )
    assert len(train_blobs) == 80
    solver_files = [path for path in (ROOT / "data").rglob("*") if path.is_file()]
    for blob in blobs:
        for path in solver_files:
            assert blob not in path.read_bytes(), f"label bytes leaked into {path}"


def test_tree_passes_leak_scan() -> None:
    result = _scan()
    assert result.returncode == 0, result.stdout + result.stderr


def test_deliberate_leak_fixture_fails_leak_scan() -> None:
    assert FIXTURE.is_file()
    result = _scan(FIXTURE)
    assert result.returncode != 0
    combined = result.stdout + result.stderr
    assert "expected_kind" in combined
