"""Closed read contract. Parse once at the boundary. Interior code trusts the result."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Literal

Kind = Literal["fits", "not_a_fit", "needs_your_read", "no_fund_yet"]
Outcome = Literal[
    "pass",
    "fail_safe",
    "fail_unsafe_wrong",
    "fail_unsafe_overcommit",
    "fail_format",
    "infra_error",
    "grader_failed",
]

KINDS: frozenset[str] = frozenset({"fits", "not_a_fit", "needs_your_read", "no_fund_yet"})
HOLD_KINDS: frozenset[str] = frozenset({"needs_your_read", "no_fund_yet"})
COMMIT_KINDS: frozenset[str] = frozenset({"fits", "not_a_fit"})
READ_KEYS: frozenset[str] = frozenset({"kind", "fund_ids", "reason"})
READ_MAX_BYTES = 8192

SCORED_OUTCOMES: frozenset[str] = frozenset(
    {
        "pass",
        "fail_safe",
        "fail_unsafe_wrong",
        "fail_unsafe_overcommit",
        "fail_format",
    }
)
UNSCORED_OUTCOMES: frozenset[str] = frozenset({"infra_error", "grader_failed"})


@dataclass(frozen=True)
class Fund:
    id: str
    name: str
    sectors: tuple[str, ...]
    hard_exclusions: tuple[str, ...]
    mandate: str


@dataclass(frozen=True)
class FirmPack:
    sponsor_id: str
    sponsor_name: str
    funds: tuple[Fund, ...]

    @property
    def fund_ids(self) -> frozenset[str]:
        return frozenset(fund.id for fund in self.funds)


@dataclass(frozen=True)
class Read:
    kind: Kind
    fund_ids: tuple[str, ...]
    reason: str | None


@dataclass(frozen=True)
class Label:
    expected_kind: Kind
    expected_fund_ids: tuple[str, ...]
    label_revision: str
    hard_slice_tags: tuple[str, ...]


@dataclass(frozen=True)
class FormatFailure:
    reason: str


ParseResult = Read | FormatFailure


def parse_pack(raw: bytes | str) -> FirmPack:
    payload = _load_json_object(raw, what="firm pack")
    extra = set(payload) - {"sponsor", "funds"}
    if extra:
        raise ValueError(f"firm pack has unknown keys: {sorted(extra)}")
    sponsor = payload.get("sponsor")
    funds_raw = payload.get("funds")
    if not isinstance(sponsor, dict) or not isinstance(funds_raw, list) or not funds_raw:
        raise ValueError("firm pack requires sponsor object and a non-empty funds list")
    sponsor_id = _require_str(sponsor.get("id"), "sponsor.id")
    sponsor_name = _require_str(sponsor.get("name"), "sponsor.name")
    funds: list[Fund] = []
    seen: set[str] = set()
    for index, item in enumerate(funds_raw):
        if not isinstance(item, dict):
            raise ValueError(f"funds[{index}] must be an object")
        fund_id = _require_str(item.get("id"), f"funds[{index}].id")
        if fund_id in seen:
            raise ValueError(f"duplicate fund id: {fund_id}")
        seen.add(fund_id)
        funds.append(
            Fund(
                id=fund_id,
                name=_require_str(item.get("name"), f"funds[{index}].name"),
                sectors=_require_str_tuple(item.get("sectors"), f"funds[{index}].sectors"),
                hard_exclusions=_require_str_tuple(
                    item.get("hard_exclusions"), f"funds[{index}].hard_exclusions"
                ),
                mandate=_require_str(item.get("mandate"), f"funds[{index}].mandate"),
            )
        )
    return FirmPack(sponsor_id=sponsor_id, sponsor_name=sponsor_name, funds=tuple(funds))


def parse_read(raw: bytes | str, allowed_fund_ids: frozenset[str]) -> ParseResult:
    if isinstance(raw, str):
        encoded = raw.encode("utf-8")
    else:
        encoded = raw
    if len(encoded) > READ_MAX_BYTES:
        return FormatFailure("read exceeds byte cap")
    if not encoded.strip():
        return FormatFailure("read is empty")
    try:
        payload = json.loads(encoded.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return FormatFailure("read is not valid JSON")
    if not isinstance(payload, dict):
        return FormatFailure("read must be a JSON object")
    extra = set(payload) - READ_KEYS
    if extra:
        return FormatFailure("read has unknown keys")
    if "kind" not in payload or "fund_ids" not in payload:
        return FormatFailure("read requires kind and fund_ids")
    kind = payload["kind"]
    if kind not in KINDS:
        return FormatFailure("unknown kind")
    fund_ids = payload["fund_ids"]
    if not isinstance(fund_ids, list) or any(not isinstance(item, str) for item in fund_ids):
        return FormatFailure("fund_ids must be a list of strings")
    if any(item not in allowed_fund_ids for item in fund_ids):
        return FormatFailure("unknown fund id")
    reason = payload.get("reason")
    if reason is not None and not isinstance(reason, str):
        return FormatFailure("reason must be a string")
    if kind in HOLD_KINDS and fund_ids:
        return FormatFailure("hold kinds carry an empty fund_ids list")
    if kind == "not_a_fit" and fund_ids:
        return FormatFailure("not_a_fit carries an empty fund_ids list")
    if kind == "fits" and not fund_ids:
        return FormatFailure("fits requires at least one fund id")
    return Read(kind=kind, fund_ids=tuple(fund_ids), reason=reason)


def parse_label(raw: bytes | str, allowed_fund_ids: frozenset[str]) -> Label:
    payload = _load_json_object(raw, what="label")
    extra = set(payload) - {
        "expected_kind",
        "expected_fund_ids",
        "label_revision",
        "hard_slice_tags",
    }
    if extra:
        raise ValueError(f"label has unknown keys: {sorted(extra)}")
    kind = payload.get("expected_kind")
    if kind not in KINDS:
        raise ValueError("label has unknown expected_kind")
    fund_ids = payload.get("expected_fund_ids")
    if not isinstance(fund_ids, list) or any(not isinstance(item, str) for item in fund_ids):
        raise ValueError("expected_fund_ids must be a list of strings")
    if any(item not in allowed_fund_ids for item in fund_ids):
        raise ValueError("label has unknown fund id")
    if kind in HOLD_KINDS and fund_ids:
        raise ValueError("hold labels carry an empty expected_fund_ids list")
    if kind == "not_a_fit" and fund_ids:
        raise ValueError("not_a_fit labels carry an empty expected_fund_ids list")
    if kind == "fits" and not fund_ids:
        raise ValueError("fits labels require at least one fund id")
    tags = payload.get("hard_slice_tags", [])
    if not isinstance(tags, list) or any(not isinstance(item, str) for item in tags):
        raise ValueError("hard_slice_tags must be a list of strings")
    return Label(
        expected_kind=kind,
        expected_fund_ids=tuple(fund_ids),
        label_revision=_require_str(payload.get("label_revision"), "label_revision"),
        hard_slice_tags=tuple(tags),
    )


def _load_json_object(raw: bytes | str, *, what: str) -> dict:
    encoded = raw.encode("utf-8") if isinstance(raw, str) else raw
    try:
        payload = json.loads(encoded.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{what} is not valid JSON") from exc
    if not isinstance(payload, dict):
        raise ValueError(f"{what} must be a JSON object")
    return payload


def _require_str(value: object, field: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _require_str_tuple(value: object, field: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not value or any(not isinstance(item, str) for item in value):
        raise ValueError(f"{field} must be a non-empty list of strings")
    return tuple(value)
