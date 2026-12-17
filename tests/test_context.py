from backend.app.db.database import SessionLocal
from backend.app.models.user import User
from backend.app.services.memory_service import create_memory
from backend.app.services.conversation_service import (
    create_conversation,
    add_message
)
from backend.app.services.context_service import build_context

db = SessionLocal()

try:

    # Create or retrieve user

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

    print("\nUSER READY")

    # 1. Create memory

    memory = create_memory(
        db=db,
        user_id=user.id,
        category="Preference",
        content="User prefers Python for development.",
        importance=5
    )

    print("\nMEMORY CREATED")

    # 2. Create conversation

    conversation = create_conversation(
        db=db,
        user_id=user.id,
        title="Context Integration Test"
    )

    print("\nCONVERSATION CREATED")

    # 3. Add messages

    add_message(
        db=db,
        conversation_id=conversation.id,
        user_id=user.id,
        role="user",
        content="I am developing an AI assistant."
    )

    add_message(
        db=db,
        conversation_id=conversation.id,
        user_id=user.id,
        role="assistant",
        content="That sounds interesting!"
    )

    print("\nMESSAGES ADDED")

    # 4. Build context

    context = build_context(
        db=db,
        user_id=user.id,
        conversation_id=conversation.id
    )

    print("\nCONTEXT GENERATED")

    print("\nCONVERSATION:")
    print(context["conversation_title"])

    print("\nLONG-TERM MEMORIES:")

    for memory in context["memories"]:
        print(memory)

    print("\nCONVERSATION HISTORY:")

    for message in context["messages"]:
        print(message["role"], ":", message["content"])

    print("\nALL CONTEXT TESTS COMPLETED!")

except Exception as e:

    db.rollback()

    print("\nERROR:", e)

finally:

    db.close()