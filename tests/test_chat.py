from backend.app.db.database import SessionLocal
from backend.app.models.user import User

from backend.app.services.conversation_service import create_conversation
from backend.app.services.memory_service import create_memory
from backend.app.services.chat_service import chat
from backend.app.services.ollama_provider import OllamaProvider
from backend.app.services.ai_engine import AIEngine


def test_chat_memory_and_history():

    db = SessionLocal()

    try:
        # Get or create test user
        user = db.query(User).filter_by(
            username="sterling_chat_test"
        ).first()

        if not user:
            user = User(
                username="sterling_chat_test",
                display_name="Sterling Test User"
            )
            db.add(user)
            db.commit()
            db.refresh(user)

        # Create a memory
        create_memory(
            db,
            user.id,
            "preference",
            "I prefer concise answers."
        )

        # Create a conversation
        conversation = create_conversation(
            db,
            user.id,
            "Sterling Chat Test"
        )

        # Initialize AI Engine
        ollama = OllamaProvider()
        ai_engine = AIEngine([ollama])

        # TEST 1: Memory
        response1 = chat(
            db,
            user.id,
            conversation.id,
            "How do I prefer my answers?",
            ai_engine
        )

        assert response1
        assert isinstance(response1, str)

        print("\n--- TEST 1: MEMORY ---")
        print("Sterling:", response1)

        # TEST 2: Conversation History
        response2 = chat(
            db,
            user.id,
            conversation.id,
            "What did I just ask you?",
            ai_engine
        )

        assert response2
        assert isinstance(response2, str)

        print("\n--- TEST 2: CONVERSATION HISTORY ---")
        print("Sterling:", response2)

        print("\n--- CHAT TEST COMPLETED ---")

    finally:
        db.close()