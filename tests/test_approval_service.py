import pytest

from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine, update
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.db.database import Base
from backend.app.models.user import User
from backend.app.models.action_approval import ActionApproval

from backend.app.services.approval_service import (
    create_approval,
    consume_approval,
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
        username="test_user",
        display_name="Test User",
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
def sample_arguments():
    return {
        "recipient": "test@example.com",
        "subject": "Test email",
        "body": "Hello from Sterling",
    }


def test_create_approval_success(db, user_id, sample_arguments):
    token = create_approval(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    assert isinstance(token, str)
    assert len(token) > 20

    approval = db.query(ActionApproval).first()

    assert approval is not None
    assert approval.user_id == user_id
    assert approval.tool_name == "send_email"
    assert approval.arguments_hash is not None
    assert approval.token_hash is not None

    # The raw token must never be stored.
    assert approval.token_hash != token


def test_consume_approval_success(db, user_id, sample_arguments):
    token = create_approval(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    result = consume_approval(
        db,
        token,
        user_id,
        "send_email",
        sample_arguments,
    )

    assert result is True

    approval = db.query(ActionApproval).first()
    assert approval.consumed_at is not None


def test_approval_cannot_be_reused(db, user_id, sample_arguments):
    token = create_approval(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    first_attempt = consume_approval(
        db,
        token,
        user_id,
        "send_email",
        sample_arguments,
    )

    second_attempt = consume_approval(
        db,
        token,
        user_id,
        "send_email",
        sample_arguments,
    )

    assert first_attempt is True
    assert second_attempt is False


def test_wrong_user_cannot_consume_approval(
    db,
    user_id,
    sample_arguments,
):
    token = create_approval(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    result = consume_approval(
        db,
        token,
        user_id + 1,
        "send_email",
        sample_arguments,
    )

    assert result is False


def test_wrong_tool_cannot_consume_approval(
    db,
    user_id,
    sample_arguments,
):
    token = create_approval(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    result = consume_approval(
        db,
        token,
        user_id,
        "delete_file",
        sample_arguments,
    )

    assert result is False


def test_modified_arguments_cannot_consume_approval(
    db,
    user_id,
    sample_arguments,
):
    token = create_approval(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    modified_arguments = {
        **sample_arguments,
        "recipient": "attacker@example.com",
    }

    result = consume_approval(
        db,
        token,
        user_id,
        "send_email",
        modified_arguments,
    )

    assert result is False


def test_expired_approval_cannot_be_consumed(
    db,
    user_id,
    sample_arguments,
):
    token = create_approval(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    expired_time = datetime.now(timezone.utc) - timedelta(seconds=10)

    db.query(ActionApproval).filter(
        ActionApproval.token_hash.is_not(None)
    ).update(
        {ActionApproval.expires_at: expired_time},
        synchronize_session=False,
    )
    db.commit()

    result = consume_approval(
        db,
        token,
        user_id,
        "send_email",
        sample_arguments,
    )

    assert result is False


def test_invalid_token_cannot_be_consumed(
    db,
    user_id,
    sample_arguments,
):
    result = consume_approval(
        db,
        "invalid-token",
        user_id,
        "send_email",
        sample_arguments,
    )

    assert result is False


def test_invalid_user_id_rejected(db, sample_arguments):
    with pytest.raises(ValueError):
        create_approval(
            db,
            0,
            "send_email",
            sample_arguments,
        )


def test_invalid_tool_name_rejected(db, user_id, sample_arguments):
    with pytest.raises(ValueError):
        create_approval(
            db,
            user_id,
            " send_email ",
            sample_arguments,
        )


def test_invalid_arguments_rejected(db, user_id):
    with pytest.raises(ValueError):
        create_approval(
            db,
            user_id,
            "send_email",
            {"invalid": object()},
        )


def test_invalid_expiration_rejected(db, user_id, sample_arguments):
    with pytest.raises(ValueError):
        create_approval(
            db,
            user_id,
            "send_email",
            sample_arguments,
            ttl_seconds=1000,
        )


def test_arguments_key_order_does_not_affect_approval(
    db,
    user_id,
):
    arguments_one = {
        "recipient": "test@example.com",
        "subject": "Test",
    }

    arguments_two = {
        "subject": "Test",
        "recipient": "test@example.com",
    }

    token = create_approval(
        db,
        user_id,
        "send_email",
        arguments_one,
    )

    result = consume_approval(
        db,
        token,
        user_id,
        "send_email",
        arguments_two,
    )

    assert result is True