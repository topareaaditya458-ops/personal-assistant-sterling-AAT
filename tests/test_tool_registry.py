import pytest

from backend.app.tools import ToolDefinition, ToolRegistry


def sample_handler():
    return "Success"


@pytest.fixture
def registry():
    return ToolRegistry()


def sample_tool(name="read_file"):
    return ToolDefinition(
        name=name,
        description="Read an authorized file.",
        parameters={"type": "object"},
        handler=sample_handler,
        requires_confirmation=False,
        category="files",
    )


def test_register_tool(registry):
    registry.register(sample_tool())

    assert registry.exists("read_file")
    assert registry.count() == 1


def test_get_tool(registry):
    tool = sample_tool()
    registry.register(tool)

    assert registry.get("read_file") is tool


def test_get_nonexistent_tool(registry):
    assert registry.get("unknown_tool") is None


def test_duplicate_registration(registry):
    registry.register(sample_tool())

    with pytest.raises(ValueError):
        registry.register(sample_tool())


def test_invalid_tool_definition(registry):
    with pytest.raises(TypeError):
        registry.register("invalid")


def test_empty_tool_name(registry):
    with pytest.raises(ValueError):
        registry.register(sample_tool(" "))


def test_invalid_tool_name(registry):
    with pytest.raises(ValueError):
        registry.register(sample_tool("read-file"))


def test_empty_description(registry):
    tool = ToolDefinition(
        name="read_file",
        description=" ",
        parameters={},
        handler=sample_handler,
    )

    with pytest.raises(ValueError):
        registry.register(tool)


def test_invalid_handler(registry):
    tool = ToolDefinition(
        name="read_file",
        description="Read a file.",
        parameters={},
        handler=None,
    )

    with pytest.raises(ValueError):
        registry.register(tool)


def test_list_tools_does_not_expose_handler(registry):
    registry.register(sample_tool())

    tools = registry.list_tools()

    assert len(tools) == 1
    assert tools[0]["name"] == "read_file"
    assert "handler" not in tools[0]


def test_list_names(registry):
    registry.register(sample_tool("read_file"))
    registry.register(sample_tool("create_file"))

    assert registry.list_names() == ["read_file", "create_file"]


def test_unregister_tool(registry):
    registry.register(sample_tool())

    assert registry.unregister("read_file") is True
    assert registry.exists("read_file") is False


def test_unregister_nonexistent_tool(registry):
    assert registry.unregister("unknown_tool") is False


def test_clear_registry(registry):
    registry.register(sample_tool())
    registry.clear()

    assert registry.count() == 0


def test_count_tools(registry):
    registry.register(sample_tool("read_file"))
    registry.register(sample_tool("create_file"))

    assert registry.count() == 2