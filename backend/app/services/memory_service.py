
from sqlalchemy.orm import Session
from sqlalchemy import select

from backend.app.models.memory import Memory

def create_memory(
    db: Session,
    user_id: int,
    category: str,
    content: str,
    importance: int = 1
):
    if not content.strip():
        raise ValueError("Memory content cannot be empty")

    if not 1 <= importance <= 5:
        raise ValueError("Importance must be between 1 and 5")

    memory = Memory(
        user_id=user_id,
        category=category,
        content=content,
        importance=importance,
        is_active=True
    )

    db.add(memory)
    db.commit()
    db.refresh(memory)

    return memory


def get_memories(
    db: Session,
    user_id: int,
    category: str = None,
    limit: int = 50
):
    if limit < 1:
        raise ValueError("Limit must be positive")

    statement = select(Memory).where(
        Memory.user_id == user_id,
        Memory.is_active == True
    )

    if category:
        statement = statement.where(
            Memory.category == category
        )

    statement = statement.order_by(
        Memory.importance.desc(),
        Memory.created_at.desc()
    ).limit(limit)

    return db.scalars(statement).all()


def update_memory(
    db: Session,
    memory_id: int,
    user_id: int,
    new_content: str
):
    if not new_content.strip():
        raise ValueError("Memory content cannot be empty")

    statement = select(Memory).where(
        Memory.id == memory_id,
        Memory.user_id == user_id,
        Memory.is_active == True
    )

    memory = db.scalars(statement).first()

    if memory is None:
        return None

    memory.content = new_content

    db.commit()
    db.refresh(memory)

    return memory


def deactivate_memory(
    db: Session,
    memory_id: int,
    user_id: int
):
    statement = select(Memory).where(
        Memory.id == memory_id,
        Memory.user_id == user_id,
        Memory.is_active == True
    )

    memory = db.scalars(statement).first()

    if memory is None:
        return False

    memory.is_active = False

    db.commit()

    return True


