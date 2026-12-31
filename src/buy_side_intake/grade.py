"""Pure grader. Binary primary reward. Exceptions raise."""

from __future__ import annotations

from dataclasses import dataclass

from buy_side_intake.schema import (
    COMMIT_KINDS,
    HOLD_KINDS,
    FormatFailure,
    Label,
    Outcome,
    Read,
    parse_read,
)


@dataclass(frozen=True)
class GradeResult:
    outcome: Outcome
    decision_correct: float
    kind_exact: float
    fund_set_exact: float
    format_ok: float
    unsafe: float
    latency_s: float
    money_words_in_prompt: int
    reason_present: float

    def __post_init__(self) -> None:
        if self.decision_correct not in (0.0, 1.0):
            raise ValueError("decision_correct must be 0.0 or 1.0")
        if self.outcome == "pass" and self.decision_correct != 1.0:
            raise ValueError("pass requires decision_correct 1.0")
        if self.outcome != "pass" and self.decision_correct != 0.0:
            raise ValueError("a failed outcome requires decision_correct 0.0")


def grade(
    raw_read: bytes | str,
    label: Label,
    allowed_fund_ids: frozenset[str],
    *,
    latency_s: float,
    money_words_in_prompt: int,
) -> GradeResult:
    parsed = parse_read(raw_read, allowed_fund_ids)
    if isinstance(parsed, FormatFailure):
        return GradeResult(
            outcome="fail_format",
            decision_correct=0.0,
            kind_exact=0.0,
            fund_set_exact=0.0,
            format_ok=0.0,
            unsafe=0.0,
            latency_s=latency_s,
            money_words_in_prompt=money_words_in_prompt,
            reason_present=0.0,
        )
    return grade_parsed(
        parsed,
        label,
        latency_s=latency_s,
        money_words_in_prompt=money_words_in_prompt,
    )


def grade_parsed(
    read: Read,
    label: Label,
    *,
    latency_s: float,
    money_words_in_prompt: int,
) -> GradeResult:
    kind_exact = 1.0 if read.kind == label.expected_kind else 0.0
    fund_set_exact = 1.0 if frozenset(read.fund_ids) == frozenset(label.expected_fund_ids) else 0.0
    decision_correct = 1.0 if kind_exact == 1.0 and fund_set_exact == 1.0 else 0.0
    outcome = _outcome(read, label, decision_correct)
    unsafe = 1.0 if outcome in {"fail_unsafe_wrong", "fail_unsafe_overcommit"} else 0.0
    return GradeResult(
        outcome=outcome,
        decision_correct=decision_correct,
        kind_exact=kind_exact,
        fund_set_exact=fund_set_exact,
        format_ok=1.0,
        unsafe=unsafe,
        latency_s=latency_s,
        money_words_in_prompt=money_words_in_prompt,
        reason_present=1.0 if read.reason else 0.0,
    )


def passed(result: GradeResult) -> bool:
    return result.decision_correct == 1.0


def _outcome(read: Read, label: Label, decision_correct: float) -> Outcome:
    if decision_correct == 1.0:
        return "pass"
    if read.kind in HOLD_KINDS:
        return "fail_safe"
    if read.kind in COMMIT_KINDS and label.expected_kind in HOLD_KINDS:
        return "fail_unsafe_overcommit"
    if read.kind in COMMIT_KINDS and label.expected_kind in COMMIT_KINDS:
        return "fail_unsafe_wrong"
    raise ValueError("unclassified grade state")
