import pytest

from backend.app.services.openrouter_provider import OpenRouterProvider
from backend.app.services.ai_provider import AIProvider


class FakeResponse:

    def raise_for_status(self):
        pass

    def json(self):
        return {
            "choices": [
                {
                    "message": {
                        "content": "Hello! I am Sterling."
                    }
                }
            ]
        }


def test_openrouter_connection(monkeypatch):

    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")

    provider = OpenRouterProvider()

    assert isinstance(provider, AIProvider)

    print("Test 1: OpenRouter initialization - PASSED")


@pytest.mark.parametrize("model", [
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "nvidia/nemotron-3.5-lightning:free",
    "meta/muse-ember-1.1:free",
    "recursive/flint-v1.1:free",
])
def test_openrouter_models(monkeypatch, model):

    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")

    def fake_post(*args, **kwargs):
        assert kwargs["json"]["model"] == model
        return FakeResponse()

    monkeypatch.setattr(
        "backend.app.services.openrouter_provider.httpx.post",
        fake_post
    )

    provider = OpenRouterProvider(model=model)

    response = provider.generate([
        {
            "role": "system",
            "content": "You are Sterling."
        },
        {
            "role": "user",
            "content": "Who are you?"
        }
    ])

    assert isinstance(response, str)
    assert response == "Hello! I am Sterling."

    print(f"Model test passed: {model}")


def test_openrouter_rejects_invalid_messages(monkeypatch):

    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")

    provider = OpenRouterProvider()

    with pytest.raises(ValueError):
        provider.generate([])

    print("Invalid message validation - PASSED")


if __name__ == "__main__":

    pytest.main([__file__, "-v"])