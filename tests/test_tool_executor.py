import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.db.database import Base
from backend.app.models.user import User

from backend.app.tools.tool_registry import (
    ToolRegistry,
    ToolDefinition,
)
from backend.app.tools.tool_executor import SecureToolExecutor

from backend.app.services.permission_service import set_permission
from backend.app.services.approval_service import create_approval


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    session = TestingSessionLocal()

    user = User(
        username="executor_test_user",
        display_name="Executor Test User",
    )

    session.add(user)
    session.commit()
    session.refresh(user)

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def user_id(db):
    return db.query(User).first().id


@pytest.fixture
def registry():
    tool_registry = ToolRegistry()

    def add_numbers(a, b):
        return a + b

    tool_registry.register(
        ToolDefinition(
            name="add_numbers",
            description="Adds two numbers.",
            parameters={
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                },
                "required": ["a", "b"],
                "additionalProperties": False,
            },
            handler=add_numbers,
            requires_confirmation=False,
            category="general",
        )
    )

    return tool_registry


@pytest.fixture
def executor(registry):
    return SecureToolExecutor(registry)


@pytest.fixture
def arguments():
    return {
        "a": 10,
        "b": 20,
    }


def test_successful_execution(db, user_id, executor, arguments):
    set_permission(
        db,
        user_id,
        "add_numbers",
        "allow",
    )

    result = executor.execute(
        db,
        user_id,
        "add_numbers",
        arguments,
    )

    assert result["status"] == "success"
    assert result["result"] == 30


def test_default_permission_requires_confirmation(
    db,
    user_id,
    executor,
    arguments,
):
    result = executor.execute(
        db,
        user_id,
        "add_numbers",
        arguments,
    )

    assert result["status"] == "confirmation_required"


def test_denied_permission_blocks_execution(
    db,
    user_id,
    executor,
    arguments,
):
    set_permission(
        db,
        user_id,
        "add_numbers",
        "deny",
    )

    result = executor.execute(
        db,
        user_id,
        "add_numbers",
        arguments,
    )

    assert result["status"] == "denied"


def test_invalid_arguments_rejected(
    db,
    user_id,
    executor,
):
    set_permission(
        db,
        user_id,
        "add_numbers",
        "allow",
    )

    result = executor.execute(
        db,
        user_id,
        "add_numbers",
        {"a": "wrong", "b": 20},
    )

    assert result["status"] == "invalid_request"


def test_unregistered_tool_rejected(
    db,
    user_id,
    executor,
):
    result = executor.execute(
        db,
        user_id,
        "unknown_tool",
        {},
    )

    assert result["status"] == "invalid_request"


def test_invalid_user_rejected(
    db,
    executor,
    arguments,
):
    result = executor.execute(
        db,
        0,
        "add_numbers",
        arguments,
    )

    assert result["status"] == "denied"


def test_approval_allows_execution(
    db,
    user_id,
    registry,
    executor,
    arguments,
):
    set_permission(
        db,
        user_id,
        "add_numbers",
        "ask",
    )

    token = create_approval(
        db,
        user_id,
        "add_numbers",
        arguments,
    )

    result = executor.execute(
        db,
        user_id,
        "add_numbers",
        arguments,
        approval_token=token,
    )

    assert result["status"] == "success"
    assert result["result"] == 30


def test_invalid_approval_blocks_execution(
    db,
    user_id,
    executor,
    arguments,
):
    set_permission(
        db,
        user_id,
        "add_numbers",
        "ask",
    )

    result = executor.execute(
        db,
        user_id,
        "add_numbers",
        arguments,
        approval_token="invalid-token",
    )

    assert result["status"] == "denied"


def test_approval_cannot_be_reused(
    db,
    user_id,
    executor,
    arguments,
):
    set_permission(
        db,
        user_id,
        "add_numbers",
        "ask",
    )

    token = create_approval(
        db,
        user_id,
        "add_numbers",
        arguments,
    )

    first_result = executor.execute(
        db,
        user_id,
        "add_numbers",
        arguments,
        approval_token=token,
    )

    second_result = executor.execute(
        db,
        user_id,
        "add_numbers",
        arguments,
        approval_token=token,
    )

    assert first_result["status"] == "success"
    assert second_result["status"] == "denied"


def test_modified_arguments_rejected(
    db,
    user_id,
    executor,
    arguments,
):
    set_permission(
        db,
        user_id,
        "add_numbers",
        "ask",
    )

    token = create_approval(
        db,
        user_id,
        "add_numbers",
        arguments,
    )

    modified_arguments = {
        "a": 100,
        "b": 200,
    }

    result = executor.execute(
        db,
        user_id,
        "add_numbers",
        modified_arguments,
        approval_token=token,
    )

    assert result["status"] == "denied"


def test_mandatory_confirmation_overrides_allow(
    db,
    user_id,
    arguments,
):
    registry = ToolRegistry()

    def sensitive_action(value):
        return f"Executed: {value}"

    registry.register(
        ToolDefinition(
            name="sensitive_action",
            description="A sensitive action.",
            parameters={
                "type": "object",
                "properties": {
                    "value": {"type": "string"},
                },
                "required": ["value"],
                "additionalProperties": False,
            },
            handler=sensitive_action,
            requires_confirmation=True,
            category="sensitive",
        )
    )

    executor = SecureToolExecutor(registry)

    set_permission(
        db,
        user_id,
        "sensitive_action",
        "allow",
    )

    action_arguments = {"value": "test"}

    result = executor.execute(
        db,
        user_id,
        "sensitive_action",
        action_arguments,
    )

    assert result["status"] == "confirmation_required"


def test_mandatory_confirmation_with_approval(
    db,
    user_id,
):
    registry = ToolRegistry()

    def sensitive_action(value):
        return f"Executed: {value}"

    registry.register(
        ToolDefinition(
            name="sensitive_action",
            description="A sensitive action.",
            parameters={
                "type": "object",
                "properties": {
                    "value": {"type": "string"},
                },
                "required": ["value"],
                "additionalProperties": False,
            },
            handler=sensitive_action,
            requires_confirmation=True,
            category="sensitive",
        )
    )

    executor = SecureToolExecutor(registry)

    action_arguments = {"value": "test"}

    set_permission(
        db,
        user_id,
        "sensitive_action",
        "allow",
    )

    token = create_approval(
        db,
        user_id,
        "sensitive_action",
        action_arguments,
    )

    result = executor.execute(
        db,
        user_id,
        "sensitive_action",
        action_arguments,
        approval_token=token,
    )

    assert result["status"] == "success"
    assert result["result"] == "Executed: test"


def test_handler_failure_is_handled(
    db,
    user_id,
):
    registry = ToolRegistry()

    def failing_action():
        raise RuntimeError("Internal test error")

    registry.register(
        ToolDefinition(
            name="failing_action",
            description="A tool that fails.",
            parameters={
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
            handler=failing_action,
            requires_confirmation=False,
            category="general",
        )
    )

    executor = SecureToolExecutor(registry)

    set_permission(
        db,
        user_id,
        "failing_action",
        "allow",
    )

    result = executor.execute(
        db,
        user_id,
        "failing_action",
        {},
    )

    assert result["status"] == "execution_failed"
    assert "Internal test error" not in result["message"]


def test_permission_revoked_before_execution(
    db,
    user_id,
    executor,
    arguments,
):
    set_permission(
        db,
        user_id,
        "add_numbers",
        "ask",
    )

    token = create_approval(
        db,
        user_id,
        "add_numbers",
        arguments,
    )

    # Permission is revoked after approval is created.
    set_permission(
        db,
        user_id,
        "add_numbers",
        "deny",
    )

    result = executor.execute(
        db,
        user_id,
        "add_numbers",
        arguments,
        approval_token=token,
    )

    assert result["status"] == "denied"