from sqlalchemy.orm import Session

from backend.app.services.memory_service import get_memories

from backend.app.services.conversation_service import (
    get_conversation,
    get_messages
)


def build_context(
    db: Session,
    user_id: int,
    conversation_id: int,
    memory_limit: int = 10,
    message_limit: int = 20
):

    # 1. Verify conversation ownership

    conversation = get_conversation(
        db=db,
        conversation_id=conversation_id,
        user_id=user_id
    )

    if not conversation:
        return None

    # 2. Retrieve long-term memories

    memories = get_memories(
        db=db,
        user_id=user_id,
        limit=memory_limit
    )

    # 3. Retrieve conversation history

    messages = get_messages(
        db=db,
        conversation_id=conversation_id,
        user_id=user_id
    )

    # 4. Limit conversation history

    messages = messages[-message_limit:]

    # 5. Prepare memory context

    memory_context = []

    for memory in memories:

        memory_context.append({
            "category": memory.category,
            "content": memory.content,
            "importance": memory.importance
        })

    # 6. Prepare conversation context

    conversation_context = []

    for message in messages:

        conversation_context.append({
            "role": message.role,
            "content": message.content
        })

    # 7. Return structured context

    return {

        "conversation_id": conversation.id,

        "conversation_title": conversation.title,

        "memories": memory_context,

        "messages": conversation_context

    }