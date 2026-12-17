import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.db.database import Base
from backend.app.models.user import User

from backend.app.tools.tool_registry import (
    ToolDefinition,
    ToolRegistry,
)

from backend.app.tools.tool_authorization import ToolAuthorization

from backend.app.services.permission_service import set_permission


@pytest.fixture
def setup():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(bind=engine)
    db = TestingSessionLocal()

    user = User(
        username="authorization_test_user",
        display_name="Authorization Test User",
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    registry = ToolRegistry()

    registry.register(
        ToolDefinition(
            name="read_file",
            description="Read a file.",
            parameters={"type": "object"},
            handler=lambda: "file contents",
        )
    )

    registry.register(
        ToolDefinition(
            name="delete_file",
            description="Delete a file.",
            parameters={"type": "object"},
            handler=lambda: True,
            requires_confirmation=True,
        )
    )

    authorization = ToolAuthorization(registry)

    yield db, user, authorization

    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_default_permission_requires_confirmation(setup):
    db, user, authorization = setup

    result = authorization.authorize(
        db, user.id, "read_file"
    )

    assert result["decision"] == "ask"


def test_allow_permission(setup):
    db, user, authorization = setup

    set_permission(db, user.id, "read_file", "allow")

    result = authorization.authorize(
        db, user.id, "read_file"
    )

    assert result["decision"] == "allow"


def test_ask_permission(setup):
    db, user, authorization = setup

    set_permission(db, user.id, "read_file", "ask")

    result = authorization.authorize(
        db, user.id, "read_file"
    )

    assert result["decision"] == "ask"


def test_deny_permission(setup):
    db, user, authorization = setup

    set_permission(db, user.id, "read_file", "deny")

    result = authorization.authorize(
        db, user.id, "read_file"
    )

    assert result["decision"] == "deny"


def test_mandatory_confirmation_overrides_allow(setup):
    db, user, authorization = setup

    set_permission(db, user.id, "delete_file", "allow")

    result = authorization.authorize(
        db, user.id, "delete_file"
    )

    assert result["decision"] == "ask"


def test_deny_overrides_mandatory_confirmation(setup):
    db, user, authorization = setup

    set_permission(db, user.id, "delete_file", "deny")

    result = authorization.authorize(
        db, user.id, "delete_file"
    )

    assert result["decision"] == "deny"


def test_unregistered_tool_is_denied(setup):
    db, user, authorization = setup

    result = authorization.authorize(
        db, user.id, "unknown_tool"
    )

    assert result["decision"] == "deny"


@pytest.mark.parametrize(
    "user_id",
    [0, -1, True, False, "1", None],
)
def test_invalid_user_id(setup, user_id):
    db, user, authorization = setup

    with pytest.raises(ValueError):
        authorization.authorize(
            db, user_id, "read_file"
        )


def test_invalid_tool_name(setup):
    db, user, authorization = setup

    with pytest.raises(ValueError):
        authorization.authorize(
            db, user.id, ""
        )