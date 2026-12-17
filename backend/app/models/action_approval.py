from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    CheckConstraint,
)
from sqlalchemy.sql import func

from backend.app.db.database import Base


class ActionApproval(Base):
    __tablename__ = "action_approvals"

    __table_args__ = (
        CheckConstraint(
            "length(token_hash) = 64",
            name="ck_action_approval_token_hash_length",
        ),
        CheckConstraint(
            "length(arguments_hash) = 64",
            name="ck_action_approval_arguments_hash_length",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    tool_name = Column(String(100), nullable=False)

    arguments_hash = Column(String(64), nullable=False)

    # Store only the SHA-256 hash of the approval token.
    # Never store the original token.
    token_hash = Column(
        String(64),
        nullable=False,
        unique=True,
        index=True,
    )

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False,
    )

    consumed_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )