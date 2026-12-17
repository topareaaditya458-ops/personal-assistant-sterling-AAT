import pytest

from backend.app.tools.tool_registry import (
    ToolDefinition,
    ToolRegistry,
)

from backend.app.tools.tool_request_validator import (
    ToolRequestValidator,
)


@pytest.fixture
def validator():
    registry = ToolRegistry()

    registry.register(
        ToolDefinition(
            name="read_file",
            description="Read a file.",
            parameters={
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string"
                    }
                },
                "required": ["filename"],
                "additionalProperties": False,
            },
            handler=lambda filename: filename,
        )
    )

    return ToolRequestValidator(registry)


def test_valid_request(validator):
    result = validator.validate(
        "read_file",
        {"filename": "report.pdf"},
    )

    assert result == {"filename": "report.pdf"}


def test_unknown_tool(validator):
    with pytest.raises(ValueError):
        validator.validate(
            "unknown_tool",
            {"filename": "report.pdf"},
        )


def test_missing_required_argument(validator):
    with pytest.raises(ValueError):
        validator.validate("read_file", {})


def test_wrong_argument_type(validator):
    with pytest.raises(ValueError):
        validator.validate(
            "read_file",
            {"filename": 123},
        )


def test_extra_argument_rejected(validator):
    with pytest.raises(ValueError):
        validator.validate(
            "read_file",
            {
                "filename": "report.pdf",
                "admin": True,
            },
        )


def test_arguments_must_be_dictionary(validator):
    with pytest.raises(ValueError):
        validator.validate(
            "read_file",
            "report.pdf",
        )


def test_empty_tool_name(validator):
    with pytest.raises(ValueError):
        validator.validate(
            "",
            {"filename": "report.pdf"},
        )


def test_invalid_registered_schema():
    registry = ToolRegistry()

    registry.register(
        ToolDefinition(
            name="broken_tool",
            description="Tool with an invalid schema.",
            parameters={
                "type": "invalid_type"
            },
            handler=lambda: None,
        )
    )

    validator = ToolRequestValidator(registry)

    with pytest.raises(ValueError):
        validator.validate("broken_tool", {})