import json
import random
from pathlib import Path

from buy_side_intake.schema import (
    COMMIT_KINDS,
    HOLD_KINDS,
    KINDS,
    FormatFailure,
    parse_pack,
    parse_read,
)

PACK = parse_pack(Path("data/firm-pack.json").read_bytes())


def test_four_kinds_are_closed() -> None:
    assert KINDS == {"fits", "not_a_fit", "needs_your_read", "no_fund_yet"}
    assert HOLD_KINDS == {"needs_your_read", "no_fund_yet"}
    assert COMMIT_KINDS == {"fits", "not_a_fit"}


def test_legal_reads_parse() -> None:
    fits = parse_read('{"kind":"fits","fund_ids":["lmm"]}', PACK.fund_ids)
    hold = parse_read('{"kind":"needs_your_read","fund_ids":[]}', PACK.fund_ids)
    assert not isinstance(fits, FormatFailure)
    assert not isinstance(hold, FormatFailure)
    assert fits.kind == "fits"
    assert hold.fund_ids == ()


def test_each_legal_kind_parses() -> None:
    payloads = (
        '{"kind":"fits","fund_ids":["lmm"]}',
        '{"kind":"not_a_fit","fund_ids":[]}',
        '{"kind":"needs_your_read","fund_ids":[]}',
        '{"kind":"no_fund_yet","fund_ids":[]}',
    )
    for raw in payloads:
        parsed = parse_read(raw, PACK.fund_ids)
        assert not isinstance(parsed, FormatFailure), raw


def test_unknown_kind_is_format_failure() -> None:
    parsed = parse_read('{"kind":"maybe","fund_ids":[]}', PACK.fund_ids)
    assert isinstance(parsed, FormatFailure)


def test_extra_keys_are_format_failure() -> None:
    parsed = parse_read('{"kind":"fits","fund_ids":["lmm"],"score":1}', PACK.fund_ids)
    assert isinstance(parsed, FormatFailure)


def test_missing_field_is_format_failure() -> None:
    parsed = parse_read('{"kind":"fits"}', PACK.fund_ids)
    assert isinstance(parsed, FormatFailure)


def test_duplicate_fund_ids_parse_without_rewrite() -> None:
    parsed = parse_read('{"kind":"fits","fund_ids":["lmm","lmm"]}', PACK.fund_ids)
    assert not isinstance(parsed, FormatFailure)
    assert parsed.fund_ids == ("lmm", "lmm")


def test_empty_file_is_format_failure() -> None:
    assert isinstance(parse_read("", PACK.fund_ids), FormatFailure)
    assert isinstance(parse_read(b"", PACK.fund_ids), FormatFailure)
    assert isinstance(parse_read("   \n", PACK.fund_ids), FormatFailure)


def test_unknown_fund_id_is_format_failure() -> None:
    parsed = parse_read('{"kind":"fits","fund_ids":["unknown"]}', PACK.fund_ids)
    assert isinstance(parsed, FormatFailure)


def test_parser_does_not_repair_prose() -> None:
    parsed = parse_read('here is the read {"kind":"fits","fund_ids":["lmm"]}', PACK.fund_ids)
    assert isinstance(parsed, FormatFailure)


def test_random_json_never_parses_as_a_legal_pass_shape_unless_valid() -> None:
    rng = random.Random(7)
    alphabet = list('{}[]":,01abcxyz_ ')
    for _ in range(200):
        blob = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 80)))
        parsed = parse_read(blob, PACK.fund_ids)
        if isinstance(parsed, FormatFailure):
            continue
        encoded = json.dumps({"kind": parsed.kind, "fund_ids": list(parsed.fund_ids)})
        again = parse_read(encoded, PACK.fund_ids)
        assert not isinstance(again, FormatFailure)


def test_pack_has_three_invented_funds() -> None:
    assert PACK.sponsor_name == "Wexley Harbor"
    assert PACK.fund_ids == {"lmm", "services", "health"}
    for fund in PACK.funds:
        assert fund.mandate
        assert fund.sectors
        assert fund.hard_exclusions
