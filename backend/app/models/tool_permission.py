from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from backend.app.db.database import Base


class ToolPermission(Base):

    __tablename__ = "tool_permissions"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "tool_name",
            name="uq_user_tool_permission"
        ),
        CheckConstraint(
            "permission_level IN ('allow', 'ask', 'deny')",
            name="ck_tool_permission_level"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    tool_name = Column(String(100), nullable=False)

    permission_level = Column(
        String(10),
        nullable=False,
        default="ask",
        server_default="ask"
    )

    expires_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    user = relationship(
        "User",
        back_populates="tool_permissions"
    )