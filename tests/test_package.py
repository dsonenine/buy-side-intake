import sys
from pathlib import Path

import buy_side_intake
from buy_side_intake.taskset import BuySideIntakeConfig, BuySideIntakeTaskset


def test_python_is_311() -> None:
    assert sys.version_info[:2] == (3, 11)


def test_exports_taskset() -> None:
    assert buy_side_intake.__all__ == ["BuySideIntakeTaskset"]
    assert buy_side_intake.BuySideIntakeTaskset is BuySideIntakeTaskset


def test_installed_package_is_the_src_tree() -> None:
    package = Path(buy_side_intake.__file__).resolve()
    assert package.name == "__init__.py"
    assert (package.parent / "taskset.py").is_file()
    assert (package.parent / "private" / "labels").is_dir()


def test_taskset_loads_empty_until_fixtures_exist() -> None:
    taskset = BuySideIntakeTaskset(BuySideIntakeConfig())
    assert list(taskset.load()) == []
