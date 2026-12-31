import buy_side_intake.schema as schema


def test_schema_module_imports() -> None:
    assert schema.__doc__ is not None
