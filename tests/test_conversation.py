from backend.app.db.database import SessionLocal

from backend.app.models.user import User

from backend.app.services.conversation_service import (
    create_conversation,
    get_conversations,
    get_conversation,
    add_message,
    get_messages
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

    # 1. Create conversation

    conversation = create_conversation(
        db=db,
        user_id=user.id,
        title="Sterling Introduction"
    )

    print("\n1. CONVERSATION CREATED:")
    print("ID:", conversation.id)
    print("Title:", conversation.title)

    # 2. Add user message

    user_message = add_message(
        db=db,
        conversation_id=conversation.id,
        user_id=user.id,
        role="user",
        content="Hello Sterling!"
    )

    print("\n2. USER MESSAGE ADDED:")
    print(user_message.content)

    # 3. Add assistant response

    assistant_message = add_message(
        db=db,
        conversation_id=conversation.id,
        user_id=user.id,
        role="assistant",
        content="Hello! I am Sterling. How can I help you?"
    )

    print("\n3. ASSISTANT RESPONSE ADDED:")
    print(assistant_message.content)

    # 4. Retrieve conversation

    retrieved = get_conversation(
        db=db,
        conversation_id=conversation.id,
        user_id=user.id
    )

    print("\n4. CONVERSATION RETRIEVED:")
    print(retrieved.title)

    # 5. Retrieve conversation history

    messages = get_messages(
        db=db,
        conversation_id=conversation.id,
        user_id=user.id
    )

    print("\n5. CONVERSATION HISTORY:")

    for message in messages:
        print(message.role, ":", message.content)

    # 6. Retrieve all conversations

    conversations = get_conversations(
        db=db,
        user_id=user.id
    )

    print("\n6. ALL USER CONVERSATIONS:")

    for item in conversations:
        print(item.id, ":", item.title)

    # 7. Test user access protection

    unauthorized = get_conversation(
        db=db,
        conversation_id=conversation.id,
        user_id=-1
    )

    print("\n7. USER ACCESS PROTECTION:")

    print("Unauthorized access:", unauthorized)

    if unauthorized is None:
        print("SECURITY TEST PASSED!")
    else:
        print("SECURITY TEST FAILED!")

    print("\nALL CONVERSATION TESTS COMPLETED!")

except Exception as e:

    db.rollback()

    print("\nERROR:", e)

finally:

    db.close()