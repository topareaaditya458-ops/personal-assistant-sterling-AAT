import os
import logging

from dotenv import load_dotenv

from backend.app.services.provider_manager import ProviderManager
from backend.app.services.ollama_provider import OllamaProvider
from backend.app.services.gemini_provider import GeminiProvider
from backend.app.services.openrouter_provider import OpenRouterProvider


load_dotenv()

logger = logging.getLogger(__name__)


def initialize_ai():

    manager = ProviderManager()

    # 1. Gemini
    if os.getenv("GEMINI_API_KEY"):
        try:
            gemini = GeminiProvider()
            manager.register_provider(gemini, priority=1)
            print("Gemini provider registered.")
        except Exception:
            logger.warning("Gemini initialization failed.")

    # 2. OpenRouter models
    if os.getenv("OPENROUTER_API_KEY"):

        models = [
            ("Nemotron Ultra",
             "nvidia/nemotron-3-ultra-550b-a55b:free", 2),

            ("Nemotron Lightning",
             "nvidia/nemotron-3.5-lightning:free", 3),

            ("Muse Ember 1.1",
             "meta/muse-ember-1.1:free", 4),

            ("Flint 1.1",
             "recursive/flint-v1.1:free", 5),
        ]

        for label, model_id, priority in models:
            try:
                provider = OpenRouterProvider(model=model_id)
                manager.register_provider(provider, priority=priority)
                print(f"{label} provider registered.")
            except Exception:
                logger.warning("%s initialization failed.", label)

    # 3. Local Ollama
    try:
        ollama = OllamaProvider()
        manager.register_provider(ollama, priority=6)
        print("Ollama provider registered.")
    except Exception:
        logger.warning("Ollama initialization failed.")

    return manager.create_engine()