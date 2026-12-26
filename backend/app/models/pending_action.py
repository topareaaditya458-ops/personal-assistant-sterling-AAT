from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    JSON,
    CheckConstraint,
    Index,
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from backend.app.db.database import Base


class PendingAction(Base):

    __tablename__ = "pending_actions"

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'approved', 'rejected', "
            "'executed', 'failed', 'expired')",
            name="ck_pending_action_status",
        ),
        Index(
            "ix_pending_actions_user_status",
            "user_id",
            "status",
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

    arguments = Column(JSON, nullable=False)

    status = Column(
        String(20),
        nullable=False,
        default="pending",
        server_default="pending",
    )

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    decided_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )

    user = relationship(
        "User",
        back_populates="pending_actions",
    )