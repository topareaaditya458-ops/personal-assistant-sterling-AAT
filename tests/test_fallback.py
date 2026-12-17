from backend.app.services.ai_initializer import initialize_ai


def test_fallback_system():

    ai_engine = initialize_ai()

    print("\nTesting Gemini to Ollama fallback...")

    response = ai_engine.generate([
        {
            "role": "user",
            "content": "Who are you? Answer in one sentence."
        }
    ])

    assert isinstance(response, str)
    assert len(response.strip()) > 0

    print("\nSterling Response:")
    print(response)

    print("\nFALLBACK SYSTEM TEST PASSED!")


if __name__ == "__main__":
    test_fallback_system()