import hashlib
import json
import secrets

from datetime import datetime, timedelta, timezone

from sqlalchemy import update
from sqlalchemy.exc import SQLAlchemyError

from backend.app.models.action_approval import ActionApproval


DEFAULT_TTL_SECONDS = 180
MAX_TTL_SECONDS = 300


def _validate_user_id(user_id: int) -> None:
    if type(user_id) is not int or user_id <= 0:
        raise ValueError("Invalid user ID.")


def _validate_tool_name(tool_name: str) -> None:
    if (
        not isinstance(tool_name, str)
        or not tool_name
        or tool_name != tool_name.strip()
        or not tool_name.replace("_", "").isalnum()
    ):
        raise ValueError("Invalid tool name.")


def _hash_arguments(arguments: dict) -> str:
    if not isinstance(arguments, dict):
        raise ValueError("Arguments must be a dictionary.")

    try:
        canonical_arguments = json.dumps(
            arguments,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )
    except (TypeError, ValueError):
        raise ValueError("Arguments must contain valid JSON data.")

    return hashlib.sha256(
        canonical_arguments.encode("utf-8")
    ).hexdigest()


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_approval(
    db,
    user_id: int,
    tool_name: str,
    arguments: dict,
    ttl_seconds: int = DEFAULT_TTL_SECONDS,
) -> str:
    """
    Create a one-time approval token.

    The raw token is returned only once.
    Only its SHA-256 hash is stored in the database.
    """

    _validate_user_id(user_id)
    _validate_tool_name(tool_name)

    if (
        type(ttl_seconds) is not int
        or ttl_seconds <= 0
        or ttl_seconds > MAX_TTL_SECONDS
    ):
        raise ValueError("Invalid approval expiration time.")

    arguments_hash = _hash_arguments(arguments)

    token = secrets.token_urlsafe(32)
    token_hash = _hash_token(token)

    now = datetime.now(timezone.utc)

    approval = ActionApproval(
        user_id=user_id,
        tool_name=tool_name,
        arguments_hash=arguments_hash,
        token_hash=token_hash,
        expires_at=now + timedelta(seconds=ttl_seconds),
    )

    try:
        db.add(approval)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise

    return token


def consume_approval(
    db,
    token: str,
    user_id: int,
    tool_name: str,
    arguments: dict,
) -> bool:
    """
    Atomically consume an approval token.

    Returns True only when:
    - The token exists.
    - It belongs to the user.
    - It matches the requested tool.
    - It matches the exact arguments.
    - It has not expired.
    - It has not already been consumed.
    """

    _validate_user_id(user_id)
    _validate_tool_name(tool_name)

    if not isinstance(token, str) or not token:
        return False

    arguments_hash = _hash_arguments(arguments)
    token_hash = _hash_token(token)

    now = datetime.now(timezone.utc)

    statement = (
        update(ActionApproval)
        .where(
            ActionApproval.token_hash == token_hash,
            ActionApproval.user_id == user_id,
            ActionApproval.tool_name == tool_name,
            ActionApproval.arguments_hash == arguments_hash,
            ActionApproval.expires_at > now,
            ActionApproval.consumed_at.is_(None),
        )
        .values(consumed_at=now)
        .returning(ActionApproval.id)
    )

    try:
        result = db.execute(statement)
        consumed_id = result.scalar_one_or_none()
        db.commit()

        return consumed_id is not None

    except SQLAlchemyError:
        db.rollback()
        raise