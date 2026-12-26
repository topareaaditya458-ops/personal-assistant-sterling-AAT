import pytest

from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine, update
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.db.database import Base
from backend.app.models.user import User
from backend.app.models.pending_action import PendingAction

from backend.app.services.pending_action_service import (
    create_pending_action,
    get_pending_action,
    list_pending_actions,
    approve_pending_action,
    reject_pending_action,
    expire_pending_actions,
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


# --------------------------------------------------
# CREATE TESTS
# --------------------------------------------------

def test_create_pending_action_success(db, user_id, sample_arguments):

    action = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    assert action is not None
    assert action.user_id == user_id
    assert action.tool_name == "send_email"
    assert action.arguments == sample_arguments
    assert action.status == "pending"
    assert action.expires_at is not None


def test_invalid_user_id_rejected(db, sample_arguments):

    with pytest.raises(ValueError):
        create_pending_action(
            db,
            0,
            "send_email",
            sample_arguments,
        )


def test_invalid_tool_name_rejected(db, user_id, sample_arguments):

    with pytest.raises(ValueError):
        create_pending_action(
            db,
            user_id,
            " send_email ",
            sample_arguments,
        )


def test_invalid_arguments_rejected(db, user_id):

    with pytest.raises(ValueError):
        create_pending_action(
            db,
            user_id,
            "send_email",
            {"invalid": object()},
        )


def test_invalid_expiration_rejected(db, user_id, sample_arguments):

    with pytest.raises(ValueError):
        create_pending_action(
            db,
            user_id,
            "send_email",
            sample_arguments,
            ttl_seconds=1000,
        )


# --------------------------------------------------
# RETRIEVAL TESTS
# --------------------------------------------------

def test_get_pending_action_success(db, user_id, sample_arguments):

    created = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    action = get_pending_action(
        db,
        user_id,
        created.id,
    )

    assert action is not None
    assert action.id == created.id


def test_wrong_user_cannot_get_pending_action(
    db,
    user_id,
    sample_arguments,
):

    created = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    result = get_pending_action(
        db,
        user_id + 1,
        created.id,
    )

    assert result is None


def test_list_pending_actions(db, user_id, sample_arguments):

    create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    create_pending_action(
        db,
        user_id,
        "delete_file",
        {"path": "test.txt"},
    )

    actions = list_pending_actions(db, user_id)

    assert len(actions) == 2

    assert all(
        action.status == "pending"
        for action in actions
    )


def test_list_excludes_expired_actions(
    db,
    user_id,
    sample_arguments,
):

    action = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    expired_time = datetime.now(timezone.utc) - timedelta(seconds=10)

    db.query(PendingAction).filter_by(
        id=action.id
    ).update(
        {PendingAction.expires_at: expired_time},
        synchronize_session=False,
    )

    db.commit()

    actions = list_pending_actions(db, user_id)

    assert len(actions) == 0


# --------------------------------------------------
# APPROVAL TESTS
# --------------------------------------------------

def test_approve_pending_action_success(
    db,
    user_id,
    sample_arguments,
):

    action = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    approved = approve_pending_action(
        db,
        user_id,
        action.id,
    )

    assert approved is not None
    assert approved.status == "approved"
    assert approved.decided_at is not None


def test_pending_action_cannot_be_approved_twice(
    db,
    user_id,
    sample_arguments,
):

    action = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    first_attempt = approve_pending_action(
        db,
        user_id,
        action.id,
    )

    second_attempt = approve_pending_action(
        db,
        user_id,
        action.id,
    )

    assert first_attempt is not None
    assert second_attempt is None


def test_wrong_user_cannot_approve_action(
    db,
    user_id,
    sample_arguments,
):

    action = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    result = approve_pending_action(
        db,
        user_id + 1,
        action.id,
    )

    assert result is None

    db.refresh(action)

    assert action.status == "pending"


def test_expired_action_cannot_be_approved(
    db,
    user_id,
    sample_arguments,
):

    action = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    expired_time = datetime.now(timezone.utc) - timedelta(seconds=10)

    db.execute(
        update(PendingAction)
        .where(PendingAction.id == action.id)
        .values(expires_at=expired_time)
    )

    db.commit()

    result = approve_pending_action(
        db,
        user_id,
        action.id,
    )

    assert result is None


# --------------------------------------------------
# REJECTION TESTS
# --------------------------------------------------

def test_reject_pending_action_success(
    db,
    user_id,
    sample_arguments,
):

    action = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    result = reject_pending_action(
        db,
        user_id,
        action.id,
    )

    assert result is True

    db.refresh(action)

    assert action.status == "rejected"
    assert action.decided_at is not None


def test_rejected_action_cannot_be_approved(
    db,
    user_id,
    sample_arguments,
):

    action = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    reject_pending_action(
        db,
        user_id,
        action.id,
    )

    result = approve_pending_action(
        db,
        user_id,
        action.id,
    )

    assert result is None


def test_wrong_user_cannot_reject_action(
    db,
    user_id,
    sample_arguments,
):

    action = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    result = reject_pending_action(
        db,
        user_id + 1,
        action.id,
    )

    assert result is False

    db.refresh(action)

    assert action.status == "pending"


# --------------------------------------------------
# EXPIRATION TESTS
# --------------------------------------------------

def test_expire_pending_actions(
    db,
    user_id,
    sample_arguments,
):

    action = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    expired_time = datetime.now(timezone.utc) - timedelta(seconds=10)

    db.execute(
        update(PendingAction)
        .where(PendingAction.id == action.id)
        .values(expires_at=expired_time)
    )

    db.commit()

    expired_count = expire_pending_actions(db)

    assert expired_count == 1

    db.refresh(action)

    assert action.status == "expired"
    assert action.decided_at is not None


def test_expiration_only_affects_expired_actions(
    db,
    user_id,
    sample_arguments,
):

    expired_action = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    active_action = create_pending_action(
        db,
        user_id,
        "delete_file",
        {"path": "test.txt"},
    )

    expired_time = datetime.now(timezone.utc) - timedelta(seconds=10)

    db.execute(
        update(PendingAction)
        .where(PendingAction.id == expired_action.id)
        .values(expires_at=expired_time)
    )

    db.commit()

    expired_count = expire_pending_actions(db)

    assert expired_count == 1

    db.refresh(expired_action)
    db.refresh(active_action)

    assert expired_action.status == "expired"
    assert active_action.status == "pending"


def test_expiration_can_be_limited_to_one_user(
    db,
    user_id,
    sample_arguments,
):

    another_user = User(
        username="another_user",
        display_name="Another User",
    )

    db.add(another_user)
    db.commit()
    db.refresh(another_user)

    action_one = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    action_two = create_pending_action(
        db,
        another_user.id,
        "send_email",
        sample_arguments,
    )

    expired_time = datetime.now(timezone.utc) - timedelta(seconds=10)

    db.execute(
        update(PendingAction)
        .values(expires_at=expired_time)
    )

    db.commit()

    expired_count = expire_pending_actions(
        db,
        user_id,
    )

    assert expired_count == 1

    db.refresh(action_one)
    db.refresh(action_two)

    assert action_one.status == "expired"
    assert action_two.status == "pending"


# --------------------------------------------------
# SECURITY TESTS
# --------------------------------------------------

def test_approval_does_not_execute_tool(
    db,
    user_id,
    sample_arguments,
):

    action = create_pending_action(
        db,
        user_id,
        "send_email",
        sample_arguments,
    )

    result = approve_pending_action(
        db,
        user_id,
        action.id,
    )

    assert result.status == "approved"

    # Approval only changes the database status.
    # Tool execution must happen through SecureToolExecutor.
    assert result.status != "executed"