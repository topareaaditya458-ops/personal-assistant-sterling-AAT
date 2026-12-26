import json

from datetime import datetime, timedelta, timezone

from sqlalchemy import update
from sqlalchemy.exc import SQLAlchemyError

from backend.app.models.pending_action import PendingAction


DEFAULT_TTL_SECONDS = 180
MAX_TTL_SECONDS = 300

VALID_STATUSES = {
    "pending",
    "approved",
    "rejected",
    "executed",
    "failed",
    "expired",
}


def _validate_user_id(user_id: int) -> None:
    if type(user_id) is not int or user_id <= 0:
        raise ValueError("Invalid user ID.")


def _validate_tool_name(tool_name: str) -> None:
    if (
        not isinstance(tool_name, str)
        or not tool_name
        or tool_name != tool_name.strip()
        or len(tool_name) > 100
        or not tool_name.replace("_", "").isalnum()
    ):
        raise ValueError("Invalid tool name.")


def _validate_arguments(arguments: dict) -> None:
    if not isinstance(arguments, dict):
        raise ValueError("Arguments must be a dictionary.")

    try:
        json.dumps(
            arguments,
            allow_nan=False,
            ensure_ascii=False,
        )
    except (TypeError, ValueError):
        raise ValueError("Arguments must contain valid JSON data.") from None


def create_pending_action(
    db,
    user_id: int,
    tool_name: str,
    arguments: dict,
    ttl_seconds: int = DEFAULT_TTL_SECONDS,
):
    """Create an action awaiting explicit user confirmation."""

    _validate_user_id(user_id)
    _validate_tool_name(tool_name)
    _validate_arguments(arguments)

    if (
        type(ttl_seconds) is not int
        or ttl_seconds <= 0
        or ttl_seconds > MAX_TTL_SECONDS
    ):
        raise ValueError("Invalid action expiration time.")

    now = datetime.now(timezone.utc)

    action = PendingAction(
        user_id=user_id,
        tool_name=tool_name,
        arguments=arguments,
        status="pending",
        expires_at=now + timedelta(seconds=ttl_seconds),
    )

    try:
        db.add(action)
        db.commit()
        db.refresh(action)

        return action

    except SQLAlchemyError:
        db.rollback()
        raise


def get_pending_action(db, user_id: int, action_id: int):
    """Retrieve an action belonging to the specified user."""

    _validate_user_id(user_id)

    if type(action_id) is not int or action_id <= 0:
        raise ValueError("Invalid action ID.")

    action = db.query(PendingAction).filter_by(
        id=action_id,
        user_id=user_id,
    ).first()

    return action


def list_pending_actions(db, user_id: int):
    """List all unexpired pending actions belonging to a user."""

    _validate_user_id(user_id)

    now = datetime.now(timezone.utc)

    try:
        return (
            db.query(PendingAction)
            .filter(
                PendingAction.user_id == user_id,
                PendingAction.status == "pending",
                PendingAction.expires_at > now,
            )
            .order_by(PendingAction.created_at.desc())
            .all()
        )

    except SQLAlchemyError:
        db.rollback()
        raise


def approve_pending_action(db, user_id: int, action_id: int):
    """
    Atomically approve a pending action.

    Only the owner can approve it.
    Expired, rejected, or previously approved actions cannot be approved.
    """

    _validate_user_id(user_id)

    if type(action_id) is not int or action_id <= 0:
        raise ValueError("Invalid action ID.")

    now = datetime.now(timezone.utc)

    statement = (
        update(PendingAction)
        .where(
            PendingAction.id == action_id,
            PendingAction.user_id == user_id,
            PendingAction.status == "pending",
            PendingAction.expires_at > now,
        )
        .values(
            status="approved",
            decided_at=now,
        )
        .returning(PendingAction.id)
        .execution_options(synchronize_session=False)
    )

    try:
        result = db.execute(statement)
        approved_id = result.scalar_one_or_none()
        db.commit()

        if approved_id is None:
            return None

        return get_pending_action(db, user_id, action_id)

    except SQLAlchemyError:
        db.rollback()
        raise


def reject_pending_action(db, user_id: int, action_id: int):
    """Atomically reject a pending action."""

    _validate_user_id(user_id)

    if type(action_id) is not int or action_id <= 0:
        raise ValueError("Invalid action ID.")

    now = datetime.now(timezone.utc)

    statement = (
        update(PendingAction)
        .where(
            PendingAction.id == action_id,
            PendingAction.user_id == user_id,
            PendingAction.status == "pending",
            PendingAction.expires_at > now,
        )
        .values(
            status="rejected",
            decided_at=now,
        )
        .returning(PendingAction.id)
        .execution_options(synchronize_session=False)
    )

    try:
        result = db.execute(statement)
        rejected_id = result.scalar_one_or_none()
        db.commit()

        if rejected_id is None:
            return False

        return True

    except SQLAlchemyError:
        db.rollback()
        raise


def expire_pending_actions(db, user_id: int | None = None) -> int:
    """Mark expired pending actions as expired."""

    now = datetime.now(timezone.utc)

    statement = (
        update(PendingAction)
        .where(
            PendingAction.status == "pending",
            PendingAction.expires_at <= now,
        )
        .values(
            status="expired",
            decided_at=now,
        )
        .returning(PendingAction.id)
        .execution_options(synchronize_session=False)
    )

    if user_id is not None:
        _validate_user_id(user_id)
        statement = statement.where(
            PendingAction.user_id == user_id
        )

    try:
        result = db.execute(statement)
        expired_ids = result.scalars().all()
        db.commit()

        return len(expired_ids)

    except SQLAlchemyError:
        db.rollback()
        raise