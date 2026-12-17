from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class ToolDefinition:
    """
    Defines a tool available to Sterling.

    Registration does not automatically grant execution permission.
    """

    name: str
    description: str
    parameters: dict[str, Any]
    handler: Callable[..., Any]
    requires_confirmation: bool = False
    category: str = "general"


class ToolRegistry:
    """
    Central registry for Sterling's available tools.
    """

    def __init__(self):
        self._tools: dict[str, ToolDefinition] = {}

    def register(self, tool: ToolDefinition) -> None:
        if not isinstance(tool, ToolDefinition):
            raise TypeError("A valid ToolDefinition is required.")

        name = tool.name

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Tool name cannot be empty.")

        if name != name.strip():
            raise ValueError("Tool name cannot contain surrounding whitespace.")

        if not name.replace("_", "").isalnum():
            raise ValueError("Tool name must contain only letters, numbers and underscores.")

        if name in self._tools:
            raise ValueError(f"Tool '{name}' is already registered.")

        if not isinstance(tool.description, str) or not tool.description.strip():
            raise ValueError("Tool description cannot be empty.")

        if not isinstance(tool.parameters, dict):
            raise ValueError("Tool parameters must be a dictionary.")

        if not callable(tool.handler):
            raise ValueError("Tool handler must be callable.")

        if not isinstance(tool.requires_confirmation, bool):
            raise ValueError("requires_confirmation must be a boolean.")

        if not isinstance(tool.category, str) or not tool.category.strip():
            raise ValueError("Tool category cannot be empty.")

        self._tools[name] = tool

    def get(self, name: str) -> ToolDefinition | None:
        if not isinstance(name, str):
            return None

        return self._tools.get(name)

    def exists(self, name: str) -> bool:
        return self.get(name) is not None

    def list_tools(self) -> list[dict[str, Any]]:
        """
        Return tool descriptions without exposing executable handlers.
        """

        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
                "requires_confirmation": tool.requires_confirmation,
                "category": tool.category,
            }
            for tool in self._tools.values()
        ]

    def list_names(self) -> list[str]:
        return list(self._tools.keys())

    def unregister(self, name: str) -> bool:
        """
        Remove a registered tool.

        Returns True if removed, otherwise False.
        """

        if not isinstance(name, str):
            return False

        return self._tools.pop(name, None) is not None

    def clear(self) -> None:
        self._tools.clear()

    def count(self) -> int:
        return len(self._tools)