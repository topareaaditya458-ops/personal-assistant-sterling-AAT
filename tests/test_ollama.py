from backend.app.services.ollama_provider import OllamaProvider
from backend.app.services.ai_provider import AIProvider


def test_ollama_provider_architecture():
    ai = OllamaProvider()
    assert isinstance(ai, AIProvider)


def test_ollama_generates_response():
    ai = OllamaProvider()

    response = ai.generate([
        {
            "role": "user",
            "content": "Who are you? Answer in two sentences."
        }
    ])

    assert isinstance(response, str)
    assert response.strip()

    print("\nSterling AI Response:")
    print(response)
    