import os
import logging

from dotenv import load_dotenv

from backend.app.services.provider_manager import ProviderManager
from backend.app.services.gemini_provider import GeminiProvider
from backend.app.services.ollama_provider import OllamaProvider


load_dotenv()

logger = logging.getLogger(__name__)


def initialize_ai():

    manager = ProviderManager()

    # Register Gemini as the primary provider
    if os.getenv("GEMINI_API_KEY"):

        try:
            gemini = GeminiProvider()

            manager.register_provider(
                provider=gemini,
                priority=1
            )

            print("Gemini provider registered.")

        except Exception as error:
            logger.warning(
                "Gemini initialization failed: %s", error
            )

    else:
        logger.warning("Gemini API key not found. Skipping Gemini.")

    # Register Ollama as the local fallback
    ollama = OllamaProvider()

    manager.register_provider(
        provider=ollama,
        priority=2
    )

    print("Ollama provider registered.")

    # Create AI Engine
    ai_engine = manager.create_engine()

    return ai_engine