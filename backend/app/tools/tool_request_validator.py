from jsonschema import Draft202012Validator, ValidationError, SchemaError

from backend.app.tools.tool_registry import ToolRegistry


class ToolRequestValidator:
    """
    Validates tool requests against registered tool schemas.
    """

    def __init__(self, registry: ToolRegistry):
        self.registry = registry

    def validate(self, tool_name: str, arguments: dict) -> dict:
        # Validate tool name
        if not isinstance(tool_name, str) or not tool_name.strip():
            raise ValueError("Invalid tool name.")

        # Check whether tool exists
        tool = self.registry.get(tool_name)

        if tool is None:
            raise ValueError("Requested tool does not exist.")

        # Validate arguments container
        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be a dictionary.")

        # Validate registered schema
        try:
            Draft202012Validator.check_schema(tool.parameters)

        except SchemaError:
            raise ValueError(
                "Registered tool has an invalid parameter schema."
            ) from None

        # Validate supplied arguments
        validator = Draft202012Validator(tool.parameters)

        errors = list(validator.iter_errors(arguments))

        if errors:
            raise ValueError(
                "Invalid tool arguments."
            )

        return arguments