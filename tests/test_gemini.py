from backend.app.services.gemini_provider import GeminiProvider
from backend.app.services.ai_provider import AIProvider


def test_gemini_connection():

    gemini = GeminiProvider()

    assert isinstance(gemini, AIProvider)

    print("Test 1: Gemini provider initialization - PASSED")


def test_gemini_response():

    gemini = GeminiProvider()

    response = gemini.generate([
        {
            "role": "system",
            "content": "You are Sterling, a concise personal AI assistant."
        },
        {
            "role": "user",
            "content": "Who are you? Answer in one sentence."
        }
    ])

    assert isinstance(response, str)
    assert len(response.strip()) > 0

    print("Test 2: Gemini response generation - PASSED")
    print("\nGemini Response:", response)


if __name__ == "__main__":

    test_gemini_connection()
    test_gemini_response()

    print("\nGEMINI TESTS COMPLETED!")