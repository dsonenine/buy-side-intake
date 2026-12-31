"""Buy-side intake taskset.

Stage 2 exports the v1 Taskset. Fixtures land in Stage 4. Until then `load`
yields nothing, so a mistaken eval cannot invent tasks.
"""

from collections.abc import Iterator

import verifiers.v1 as vf


class BuySideIntakeData(vf.TaskData):
    """One arrival. Label fields stay on the evaluator and never enter the prompt."""

    split: str = "train"


class BuySideIntakeTask(vf.Task[BuySideIntakeData]):
    NEEDS_CONTAINER = True

    def passed(self, trace: vf.Trace) -> bool:
        reward = trace.rewards.get("decision_correct")
        return reward is not None and reward.score == 1.0


class BuySideIntakeConfig(vf.TasksetConfig):
    split: str = "train"


class BuySideIntakeTaskset(vf.Taskset[BuySideIntakeTask, BuySideIntakeConfig]):
    def load(self) -> Iterator[BuySideIntakeTask]:
        return iter(())
