from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError

from backend.app.models.tool_permission import ToolPermission


VALID_PERMISSION_LEVELS = {"allow", "ask", "deny"}


def _validate_user_id(user_id):
    if type(user_id) is not int or user_id <= 0:
        raise ValueError("Invalid user ID.")


def _validate_tool_name(tool_name):
    if not isinstance(tool_name, str) or not tool_name.strip():
        raise ValueError("Invalid tool name.")

    tool_name = tool_name.strip()

    if len(tool_name) > 100:
        raise ValueError("Tool name is too long.")

    return tool_name


def set_permission(
    db,
    user_id: int,
    tool_name: str,
    permission_level: str,
    expires_at=None
):
    _validate_user_id(user_id)
    tool_name = _validate_tool_name(tool_name)

    if (
        not isinstance(permission_level, str)
        or permission_level not in VALID_PERMISSION_LEVELS
    ):
        raise ValueError("Invalid permission level.")

    if expires_at is not None:
        if not isinstance(expires_at, datetime):
            raise ValueError("Invalid expiration date.")

        if (
            expires_at.tzinfo is None
            or expires_at.utcoffset() is None
        ):
            raise ValueError(
                "Expiration date must include a timezone."
            )

        if expires_at <= datetime.now(timezone.utc):
            raise ValueError(
                "Expiration date must be in the future."
            )

    permission = db.query(ToolPermission).filter_by(
        user_id=user_id,
        tool_name=tool_name
    ).first()

    if permission:
        permission.permission_level = permission_level
        permission.expires_at = expires_at
    else:
        permission = ToolPermission(
            user_id=user_id,
            tool_name=tool_name,
            permission_level=permission_level,
            expires_at=expires_at
        )

        db.add(permission)

    try:
        db.commit()
        db.refresh(permission)
        return permission

    except IntegrityError:
        db.rollback()
        raise ValueError(
            "Could not save permission. Please retry."
        ) from None

    except Exception:
        db.rollback()
        raise


def get_permission(db, user_id: int, tool_name: str) -> str:
    _validate_user_id(user_id)
    tool_name = _validate_tool_name(tool_name)

    permission = db.query(ToolPermission).filter_by(
        user_id=user_id,
        tool_name=tool_name
    ).first()

    if permission is None:
        return "ask"

    if permission.expires_at is not None:
        if permission.expires_at <= datetime.now(timezone.utc):
            return "ask"

    return permission.permission_level


def revoke_permission(db, user_id: int, tool_name: str) -> bool:
    _validate_user_id(user_id)
    tool_name = _validate_tool_name(tool_name)

    permission = db.query(ToolPermission).filter_by(
        user_id=user_id,
        tool_name=tool_name
    ).first()

    if permission is None:
        return False

    try:
        db.delete(permission)
        db.commit()
        return True

    except Exception:
        db.rollback()
        raise