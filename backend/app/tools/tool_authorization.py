from backend.app.tools.tool_registry import ToolRegistry
from backend.app.services.permission_service import get_permission


class ToolAuthorization:
    """
    Determines whether a user is authorized to execute a registered tool.

    This class does not execute tools or request user confirmation.
    """

    def __init__(self, registry: ToolRegistry):
        self.registry = registry

    def authorize(self, db, user_id: int, tool_name: str) -> dict:

        # Validate authenticated user ID.
        # The user_id must come from the trusted backend,
        # never directly from an AI-generated tool request.
        if type(user_id) is not int or user_id <= 0:
            raise ValueError("Invalid user ID.")

        # Validate tool name.
        if not isinstance(tool_name, str) or not tool_name.strip():
            raise ValueError("Invalid tool name.")

        # Look up registered tool.
        tool = self.registry.get(tool_name)

        if tool is None:
            return {
                "decision": "deny",
                "reason": "Tool is not registered."
            }

        # Retrieve user's configured permission.
        permission = get_permission(
            db=db,
            user_id=user_id,
            tool_name=tool_name
        )

        # Explicit denial always takes priority.
        if permission == "deny":
            return {
                "decision": "deny",
                "reason": "User has denied permission for this tool."
            }

        # Mandatory tool confirmation cannot be bypassed.
        if tool.requires_confirmation:
            return {
                "decision": "ask",
                "reason": "This tool always requires user confirmation."
            }

        # User has not granted automatic permission.
        if permission == "ask":
            return {
                "decision": "ask",
                "reason": "User confirmation is required."
            }

        # Automatic execution is permitted.
        if permission == "allow":
            return {
                "decision": "allow",
                "reason": "User permission allows execution."
            }

        # Fail closed if an unexpected permission value appears.
        return {
            "decision": "deny",
            "reason": "Unrecognized permission level."
        }