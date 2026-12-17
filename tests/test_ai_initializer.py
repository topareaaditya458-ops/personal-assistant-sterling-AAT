from backend.app.services import ai_initializer
from backend.app.services.ai_engine import AIEngine


class FakeProvider:

    def __init__(self, model=None):
        self.model = model

    def generate(self, messages):
        return "Hello! I am Sterling."


class FakeLocalProvider(FakeProvider):
    is_local = True


def setup_fake_providers(monkeypatch):

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")

    monkeypatch.setattr(
        ai_initializer, "GeminiProvider", FakeProvider
    )

    monkeypatch.setattr(
        ai_initializer, "OpenRouterProvider", FakeProvider
    )

    monkeypatch.setattr(
        ai_initializer, "OllamaProvider", FakeLocalProvider
    )


def test_ai_initialization(monkeypatch):

    setup_fake_providers(monkeypatch)

    ai_engine = ai_initializer.initialize_ai()

    assert isinstance(ai_engine, AIEngine)
    assert len(ai_engine.providers) == 6

    print("Test 1: AI Engine initialization - PASSED")


def test_provider_registration(monkeypatch):

    setup_fake_providers(monkeypatch)

    ai_engine = ai_initializer.initialize_ai()

    models = [
        provider.model
        for provider in ai_engine.providers
        if provider.model is not None
    ]

    assert models == [
        "nvidia/nemotron-3-ultra-550b-a55b:free",
        "nvidia/nemotron-3.5-lightning:free",
        "meta/muse-ember-1.1:free",
        "recursive/flint-v1.1:free",
    ]

    print("Test 2: All OpenRouter models registered - PASSED")


def test_ai_response(monkeypatch):

    setup_fake_providers(monkeypatch)

    ai_engine = ai_initializer.initialize_ai()

    response = ai_engine.generate([
        {
            "role": "user",
            "content": "Who are you?"
        }
    ])

    assert isinstance(response, str)
    assert response == "Hello! I am Sterling."

    print("Test 3: AI response generation - PASSED")


if __name__ == "__main__":

    test_ai_initialization()
    test_provider_registration()
    test_ai_response()

    print("\nAI INITIALIZER TESTS COMPLETED!")