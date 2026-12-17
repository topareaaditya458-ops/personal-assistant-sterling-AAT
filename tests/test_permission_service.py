from datetime import datetime, timedelta, timezone

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.db.database import Base
from backend.app.models.user import User
from backend.app.models.tool_permission import ToolPermission

from backend.app.services.permission_service import (
    set_permission,
    get_permission,
    revoke_permission,
)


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
        username="permission_test_user",
        display_name="Permission Test User",
    )

    session.add(user)
    session.commit()
    session.refresh(user)

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


# --------------------------------------------------
# DEFAULT PERMISSION
# --------------------------------------------------

def test_default_permission_is_ask(db):
    user = db.query(User).first()

    result = get_permission(
        db,
        user.id,
        "read_file",
    )

    assert result == "ask"


# --------------------------------------------------
# CREATE PERMISSIONS
# --------------------------------------------------

@pytest.mark.parametrize("level", ["allow", "ask", "deny"])
def test_create_permission(db, level):
    user = db.query(User).first()

    permission = set_permission(
        db,
        user.id,
        "read_file",
        level,
    )

    assert permission.permission_level == level

    result = get_permission(
        db,
        user.id,
        "read_file",
    )

    assert result == level


# --------------------------------------------------
# UPDATE PERMISSION
# --------------------------------------------------

def test_update_existing_permission(db):
    user = db.query(User).first()

    set_permission(
        db,
        user.id,
        "read_file",
        "allow",
    )

    updated = set_permission(
        db,
        user.id,
        "read_file",
        "deny",
    )

    permissions = db.query(ToolPermission).filter_by(
        user_id=user.id,
        tool_name="read_file",
    ).all()

    assert len(permissions) == 1
    assert updated.permission_level == "deny"


# --------------------------------------------------
# EXPIRATION
# --------------------------------------------------

def test_future_expiration_is_accepted(db):
    user = db.query(User).first()

    expiry = datetime.now(timezone.utc) + timedelta(days=1)

    permission = set_permission(
        db,
        user.id,
        "read_file",
        "allow",
        expires_at=expiry,
    )

    assert permission.expires_at is not None


def test_naive_expiration_is_rejected(db):
    user = db.query(User).first()

    expiry = datetime.now()

    with pytest.raises(ValueError):
        set_permission(
            db,
            user.id,
            "read_file",
            "allow",
            expires_at=expiry,
        )


def test_past_expiration_is_rejected(db):
    user = db.query(User).first()

    expiry = datetime.now(timezone.utc) - timedelta(days=1)

    with pytest.raises(ValueError):
        set_permission(
            db,
            user.id,
            "read_file",
            "allow",
            expires_at=expiry,
        )


# --------------------------------------------------
# REVOKE PERMISSION
# --------------------------------------------------

def test_revoke_existing_permission(db):
    user = db.query(User).first()

    set_permission(
        db,
        user.id,
        "read_file",
        "allow",
    )

    result = revoke_permission(
        db,
        user.id,
        "read_file",
    )

    assert result is True

    assert get_permission(
        db,
        user.id,
        "read_file",
    ) == "ask"


def test_revoke_nonexistent_permission(db):
    user = db.query(User).first()

    result = revoke_permission(
        db,
        user.id,
        "unknown_tool",
    )

    assert result is False


# --------------------------------------------------
# INVALID INPUTS
# --------------------------------------------------

@pytest.mark.parametrize("user_id", [0, -1, True, False, "1", None])
def test_invalid_user_id(db, user_id):
    with pytest.raises(ValueError):
        get_permission(
            db,
            user_id,
            "read_file",
        )


@pytest.mark.parametrize(
    "tool_name",
    ["", "   ", None, 123],
)
def test_invalid_tool_name(db, tool_name):
    user = db.query(User).first()

    with pytest.raises(ValueError):
        get_permission(
            db,
            user.id,
            tool_name,
        )


@pytest.mark.parametrize(
    "level",
    ["invalid", "", None, 123, []],
)
def test_invalid_permission_level(db, level):
    user = db.query(User).first()

    with pytest.raises(ValueError):
        set_permission(
            db,
            user.id,
            "read_file",
            level,
        )


def test_tool_name_too_long(db):
    user = db.query(User).first()

    with pytest.raises(ValueError):
        set_permission(
            db,
            user.id,
            "a" * 101,
            "allow",
        )


# --------------------------------------------------
# DATABASE STATE
# --------------------------------------------------

def test_permission_belongs_to_correct_user(db):
    first_user = db.query(User).first()

    second_user = User(
        username="second_permission_user",
        display_name="Second User",
    )

    db.add(second_user)
    db.commit()
    db.refresh(second_user)

    set_permission(
        db,
        first_user.id,
        "read_file",
        "allow",
    )

    assert get_permission(
        db,
        second_user.id,
        "read_file",
    ) == "ask"