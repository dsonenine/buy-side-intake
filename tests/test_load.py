from buy_side_intake.taskset import BuySideIntakeConfig, BuySideIntakeTaskset


def test_train_loads_80() -> None:
    tasks = list(BuySideIntakeTaskset(BuySideIntakeConfig(split="train")).load())
    assert len(tasks) == 80
    assert [task.data.id for task in tasks] == [f"train-{i:03d}" for i in range(1, 81)]


def test_heldout_loads_64() -> None:
    tasks = list(BuySideIntakeTaskset(BuySideIntakeConfig(split="heldout")).load())
    assert len(tasks) == 64
    assert [task.data.id for task in tasks] == [f"heldout-{i:03d}" for i in range(1, 65)]


def test_hard_only_loads_hard_heldout() -> None:
    tasks = list(BuySideIntakeTaskset(BuySideIntakeConfig(split="heldout", hard_only=True)).load())
    assert len(tasks) == 24


def test_content_change_changes_hash() -> None:
    task = next(iter(BuySideIntakeTaskset(BuySideIntakeConfig(split="train")).load()))
    mutated = task.with_data(teaser_sha256="0" * 64)
    assert mutated.hash != task.hash


def test_unknown_split_fails_closed() -> None:
    taskset = BuySideIntakeTaskset(BuySideIntakeConfig(split="all"))
    try:
        list(taskset.load())
    except ValueError as exc:
        assert "unknown split" in str(exc)
    else:
        raise AssertionError("unknown split must fail closed")
