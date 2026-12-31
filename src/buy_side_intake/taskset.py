"""Buy-side intake taskset. One arrival, one structured read, isolated grade."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterator
from importlib.resources import files
from pathlib import Path

import verifiers.v1 as vf

from buy_side_intake.grade import grade
from buy_side_intake.schema import READ_MAX_BYTES, parse_label, parse_pack, parse_read
from buy_side_intake.visibility import (
    IMAGE,
    LABEL_PATH,
    OUTPUT_DIR,
    PACK_PATH,
    PROMPT,
    READ_PATH,
    TEASER_PATH,
)

SPLITS = frozenset({"train", "heldout"})
CANONICAL = {
    "train": "train-{idx:03d}",
    "heldout": "heldout-{idx:03d}",
}


class BuySideIntakeData(vf.TaskData):
    """One arrival. Label fields stay on the evaluator and never enter the prompt."""

    split: str = "train"
    teaser_sha256: str = ""
    expected_kind: str = ""
    expected_fund_ids: tuple[str, ...] = ()
    label_revision: str = ""
    hard_slice_tags: tuple[str, ...] = ()


class BuySideIntakeTask(vf.Task[BuySideIntakeData]):
    NEEDS_CONTAINER = True

    def passed(self, trace: vf.Trace) -> bool:
        reward = trace.rewards.get("decision_correct")
        return reward is not None and reward.score == 1.0

    async def setup(self, trace: vf.Trace, runtime: vf.Runtime) -> None:
        teaser = _read_teaser(self.data.split, self.data.id or "")
        pack = _read_pack()
        await runtime.write(TEASER_PATH, teaser)
        await runtime.write(PACK_PATH, pack)
        await runtime.write(READ_PATH, b"")

    async def finalize(self, trace: vf.Trace, runtime: vf.Runtime) -> None:
        raw = await runtime.read(READ_PATH, max_bytes=READ_MAX_BYTES)
        pack = parse_pack(_read_pack())
        parsed = parse_read(raw, pack.fund_ids)
        if hasattr(parsed, "kind"):
            trace.info["read"] = {
                "kind": parsed.kind,
                "fund_ids": list(parsed.fund_ids),
                "reason": parsed.reason,
            }
        else:
            trace.info["read"] = {"format_failure": parsed.reason}

    async def stage_verifier(self, trace: vf.Trace, runtime: vf.Runtime) -> None:
        label = _read_label(self.data.split, self.data.id or "")
        await runtime.write(LABEL_PATH, label)

    @vf.reward
    async def decision_correct(self, trace: vf.Trace, runtime: vf.Runtime) -> float:
        result = await _score(self.data, runtime)
        trace.info["outcome"] = result.outcome
        return result.decision_correct

    @vf.metric
    async def kind_exact(self, runtime: vf.Runtime) -> float:
        return (await _score(self.data, runtime)).kind_exact

    @vf.metric
    async def fund_set_exact(self, runtime: vf.Runtime) -> float:
        return (await _score(self.data, runtime)).fund_set_exact

    async def validate(self, trace: vf.Trace, runtime: vf.Runtime) -> bool:
        label = parse_label(
            _read_label(self.data.split, self.data.id or ""),
            parse_pack(_read_pack()).fund_ids,
        )
        gold = {
            "kind": label.expected_kind,
            "fund_ids": list(label.expected_fund_ids),
        }
        await runtime.write(READ_PATH, json.dumps(gold).encode("utf-8"))
        await self.stage_verifier(trace, runtime)
        await self.score(trace, runtime)
        reward = trace.rewards.get("decision_correct")
        return reward is not None and reward.score == 1.0


class BuySideIntakeConfig(vf.TasksetConfig):
    split: str = "train"
    hard_only: bool = False


class BuySideIntakeTaskset(vf.Taskset[BuySideIntakeTask, BuySideIntakeConfig]):
    def load(self) -> Iterator[BuySideIntakeTask]:
        split = self.config.split
        if split not in SPLITS:
            raise ValueError(f"unknown split: {split}")
        rows = _index_rows(split, hard_only=self.config.hard_only)
        pack = parse_pack(_read_pack())
        for row in rows:
            slug = row["id"]
            teaser = _read_teaser(split, slug)
            label = _optional_label(split, slug, pack.fund_ids)
            data = BuySideIntakeData(
                id=slug,
                name=slug,
                prompt=PROMPT,
                split=split,
                teaser_sha256=hashlib.sha256(teaser).hexdigest(),
                expected_kind="" if label is None else label.expected_kind,
                expected_fund_ids=() if label is None else label.expected_fund_ids,
                label_revision="" if label is None else label.label_revision,
                hard_slice_tags=() if label is None else label.hard_slice_tags,
                image=IMAGE,
                workdir="/app",
                scoring=vf.ScoringConfig(mode="isolated"),
                network=vf.NetworkPolicyConfig(allow=[]),
                artifacts=[vf.Artifact(source=OUTPUT_DIR)],
            )
            yield BuySideIntakeTask(data, self.config.task)


async def _score(data: BuySideIntakeData, runtime: vf.Runtime):
    raw = await runtime.read(READ_PATH, max_bytes=READ_MAX_BYTES)
    pack = parse_pack(_read_pack())
    label = parse_label(_read_label(data.split, data.id or ""), pack.fund_ids)
    return grade(
        raw,
        label,
        pack.fund_ids,
        latency_s=0.0,
        money_words_in_prompt=0,
    )


def _repo_root() -> Path | None:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "data" / "firm-pack.json").is_file():
            return parent
    return None


def _read_pack() -> bytes:
    packaged = files("buy_side_intake").joinpath("data/firm-pack.json")
    if packaged.is_file():
        return packaged.read_bytes()
    root = _repo_root()
    if root is None:
        raise FileNotFoundError("firm pack is missing")
    return (root / "data" / "firm-pack.json").read_bytes()


def _read_teaser(split: str, slug: str) -> bytes:
    packaged = files("buy_side_intake").joinpath(f"data/{split}/{slug}.txt")
    if packaged.is_file():
        return packaged.read_bytes()
    root = _repo_root()
    if root is None:
        raise FileNotFoundError(f"teaser missing: {slug}")
    path = root / "data" / split / f"{slug}.txt"
    if not path.is_file():
        raise FileNotFoundError(f"teaser missing: {slug}")
    return path.read_bytes()


def _read_label(split: str, slug: str) -> bytes:
    packaged = files("buy_side_intake").joinpath(f"private/labels/{split}/{slug}.json")
    if packaged.is_file():
        return packaged.read_bytes()
    root = _repo_root()
    if root is None:
        raise FileNotFoundError(f"label missing: {slug}")
    path = root / "src" / "buy_side_intake" / "private" / "labels" / split / f"{slug}.json"
    if not path.is_file():
        raise FileNotFoundError(f"label missing: {slug}")
    return path.read_bytes()


def _optional_label(split: str, slug: str, fund_ids: frozenset[str]):
    try:
        return parse_label(_read_label(split, slug), fund_ids)
    except FileNotFoundError:
        return None


def _index_rows(split: str, *, hard_only: bool) -> list[dict]:
    packaged = files("buy_side_intake").joinpath("data/index.json")
    if packaged.is_file():
        rows = json.loads(packaged.read_text(encoding="utf-8"))
    else:
        root = _repo_root()
        if root is None:
            raise FileNotFoundError("index missing")
        rows = json.loads((root / "data" / "index.json").read_text(encoding="utf-8"))
    selected = [row for row in rows if row["split"] == split]
    if hard_only:
        selected = [row for row in selected if row["hard"]]
    selected.sort(key=lambda row: row["id"])
    expected = 80 if split == "train" else 64
    if not hard_only and len(selected) != expected:
        raise ValueError(f"{split} index count {len(selected)} != {expected}")
    return selected
