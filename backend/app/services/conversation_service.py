from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from backend.app.models.user import User
from backend.app.models.conversation import Conversation
from backend.app.models.message import Message


# 1. Create a new conversation

def create_conversation(
    db: Session,
    user_id: int,
    title: str = None
):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        return None

    conversation = Conversation(
        user_id=user_id,
        title=title
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


# 2. Retrieve all conversations

def get_conversations(
    db: Session,
    user_id: int
):

    return db.query(Conversation).filter(
        Conversation.user_id == user_id
    ).order_by(
        desc(Conversation.updated_at)
    ).all()


# 3. Retrieve a particular conversation

def get_conversation(
    db: Session,
    conversation_id: int,
    user_id: int
):

    return db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == user_id
    ).first()


# 4. Add a message to a conversation

def add_message(
    db: Session,
    conversation_id: int,
    user_id: int,
    role: str,
    content: str
):

    if role not in ["user", "assistant", "system"]:
        raise ValueError("Invalid message role")

    if not content or not content.strip():
        raise ValueError("Message content cannot be empty")

    conversation = get_conversation(
        db,
        conversation_id,
        user_id
    )

    if not conversation:
        return None

    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content
    )

    db.add(message)

    conversation.updated_at = func.now()

    db.commit()
    db.refresh(message)

    return message


# 5. Retrieve conversation history

def get_messages(
    db: Session,
    conversation_id: int,
    user_id: int
):

    conversation = get_conversation(
        db,
        conversation_id,
        user_id
    )

    if not conversation:
        return None

    return db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(
        Message.created_at.asc(),
        Message.id.asc()
    ).all()