from backend.app.db.database import SessionLocal
from backend.app.models.user import User

from backend.app.services.memory_service import (
    create_memory,
    get_memories,
    update_memory,
    deactivate_memory
)

db = SessionLocal()

try:

    # Create or retrieve test user

    user = db.query(User).filter(
        User.username == "sterling_test"
    ).first()

    if user is None:
        user = User(
            username="sterling_test",
            display_name="Sterling Test User"
        )

        db.add(user)
        db.commit()
        db.refresh(user)

    print("\nUSER READY:", user.id)

    # 1. Create memory

    memory = create_memory(
        db=db,
        user_id=user.id,
        category="Project",
        content="User is developing an AI assistant called Sterling.",
        importance=5
    )

    print("\n1. MEMORY CREATED:", memory.content)

    # 2. Retrieve memories

    memories = get_memories(
        db=db,
        user_id=user.id
    )

    print("\n2. RETRIEVED MEMORIES:")

    for item in memories:
        print(item.id, item.category, item.content)

    # 3. Update memory

    updated = update_memory(
        db=db,
        memory_id=memory.id,
        user_id=user.id,
        new_content="User is developing Sterling using Python and PostgreSQL."
    )

    print("\n3. UPDATED MEMORY:", updated.content)

    # 4. Deactivate memory

    result = deactivate_memory(
        db=db,
        memory_id=memory.id,
        user_id=user.id
    )

    print("\n4. MEMORY DEACTIVATED:", result)

    print("\nALL MEMORY TESTS COMPLETED!")

except Exception as e:

    db.rollback()
    print("\nERROR:", e)

finally:
    db.close()