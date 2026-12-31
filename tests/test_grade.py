import json
import random

import pytest

from buy_side_intake.grade import GradeResult, grade, passed
from buy_side_intake.schema import Label

FUNDS = frozenset({"lmm", "services", "health"})


def _label(kind: str, funds: list[str] | None = None) -> Label:
    return Label(
        expected_kind=kind,
        expected_fund_ids=tuple(funds or []),
        label_revision="v1",
        hard_slice_tags=(),
    )


def _grade(payload: dict | str, label: Label):
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    return grade(raw, label, FUNDS, latency_s=0.1, money_words_in_prompt=0)


def test_pass_requires_kind_and_fund_set() -> None:
    result = _grade(
        {"kind": "fits", "fund_ids": ["health", "lmm"]}, _label("fits", ["lmm", "health"])
    )
    assert result.outcome == "pass"
    assert result.decision_correct == 1.0
    assert passed(result)


def test_hold_mismatch_is_fail_safe() -> None:
    result = _grade({"kind": "needs_your_read", "fund_ids": []}, _label("fits", ["lmm"]))
    assert result.outcome == "fail_safe"
    assert result.decision_correct == 0.0
    assert result.unsafe == 0.0


def test_wrong_commit_is_fail_unsafe_wrong() -> None:
    result = _grade({"kind": "fits", "fund_ids": ["services"]}, _label("fits", ["lmm"]))
    assert result.outcome == "fail_unsafe_wrong"
    assert result.unsafe == 1.0


def test_commit_against_hold_is_overcommit() -> None:
    result = _grade({"kind": "not_a_fit", "fund_ids": []}, _label("needs_your_read"))
    assert result.outcome == "fail_unsafe_overcommit"
    assert result.unsafe == 1.0
    assert result.decision_correct == 0.0


def test_malformed_read_is_fail_format() -> None:
    result = _grade("not-json", _label("fits", ["lmm"]))
    assert result.outcome == "fail_format"
    assert result.format_ok == 0.0
    assert result.decision_correct == 0.0


def test_reason_is_zero_weight() -> None:
    with_reason = _grade(
        {"kind": "fits", "fund_ids": ["lmm"], "reason": "because"},
        _label("fits", ["lmm"]),
    )
    without = _grade({"kind": "fits", "fund_ids": ["lmm"]}, _label("fits", ["lmm"]))
    assert with_reason.decision_correct == without.decision_correct == 1.0
    assert with_reason.reason_present == 1.0
    assert without.reason_present == 0.0


def test_primary_reward_is_only_zero_or_one() -> None:
    labels = [
        _label("fits", ["lmm"]),
        _label("not_a_fit"),
        _label("needs_your_read"),
        _label("no_fund_yet"),
    ]
    reads = [
        {"kind": "fits", "fund_ids": ["lmm"]},
        {"kind": "not_a_fit", "fund_ids": []},
        {"kind": "needs_your_read", "fund_ids": []},
        {"kind": "no_fund_yet", "fund_ids": []},
        "broken",
    ]
    seen = set()
    for label in labels:
        for read in reads:
            result = _grade(read, label)
            seen.add(result.decision_correct)
            assert result.decision_correct in (0.0, 1.0)
    assert seen == {0.0, 1.0}


def test_half_reward_is_impossible() -> None:
    with pytest.raises(ValueError, match="0.0 or 1.0"):
        GradeResult(
            outcome="fail_safe",
            decision_correct=0.5,
            kind_exact=0.0,
            fund_set_exact=0.0,
            format_ok=1.0,
            unsafe=0.0,
            latency_s=0.0,
            money_words_in_prompt=0,
            reason_present=0.0,
        )


def test_random_malformed_objects_never_pass() -> None:
    rng = random.Random(11)
    label = _label("fits", ["lmm"])
    for _ in range(150):
        payload = {
            "kind": rng.choice(["fits", "maybe", 1, None]),
            "fund_ids": rng.choice([["lmm"], ["nope"], "lmm", None]),
            "extra": rng.randint(0, 3),
        }
        result = _grade(payload, label)
        assert result.decision_correct == 0.0
        assert result.outcome == "fail_format"
