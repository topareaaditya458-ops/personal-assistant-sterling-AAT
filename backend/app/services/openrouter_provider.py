import os
import httpx

from dotenv import load_dotenv
from backend.app.services.ai_provider import AIProvider

load_dotenv()


class OpenRouterProvider(AIProvider):

    def __init__(
        self,
        model: str = "nvidia/nemotron-3.5-lightning:free"
    ):

        self.api_key = os.getenv("OPENROUTER_API_KEY")

        if not self.api_key:
            raise ValueError(
                "OPENROUTER_API_KEY is missing from .env"
            )

        if not isinstance(model, str) or not model.strip():
            raise ValueError("A valid model name is required.")

        self.model = model.strip()

        self.base_url = (
            "https://openrouter.ai/api/v1/chat/completions"
        )

        self.timeout = httpx.Timeout(
            connect=10.0,
            read=180.0,
            write=30.0,
            pool=10.0
        )

    def generate(self, messages: list[dict]) -> str:

        if not isinstance(messages, list) or not messages:
            raise ValueError("Messages must be a non-empty list.")

        allowed_roles = {"system", "user", "assistant"}

        for message in messages:

            if not isinstance(message, dict):
                raise ValueError("Invalid message format.")

            if message.get("role") not in allowed_roles:
                raise ValueError("Invalid message role.")

            content = message.get("content")

            if not isinstance(content, str) or not content.strip():
                raise ValueError("Invalid message content.")

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 2048,
            "reasoning": {
                "effort": "medium"
            }
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "X-Title": "Sterling AI Assistant"
        }

        try:

            response = httpx.post(
                self.base_url,
                headers=headers,
                json=payload,
                timeout=self.timeout
            )

            response.raise_for_status()

        except httpx.TimeoutException:
            raise RuntimeError(
                "OpenRouter request timed out."
            ) from None

        except httpx.HTTPStatusError:
            raise RuntimeError(
                "OpenRouter returned an HTTP error."
            ) from None

        except httpx.RequestError:
            raise RuntimeError(
                "Could not connect to OpenRouter."
            ) from None

        try:
            result = response.json()

        except ValueError:
            raise RuntimeError(
                "OpenRouter returned invalid JSON."
            ) from None

        if not isinstance(result, dict):
            raise RuntimeError(
                "OpenRouter returned an invalid response."
            )

        choices = result.get("choices", [])

        if not isinstance(choices, list) or not choices:
            raise RuntimeError(
                "OpenRouter returned no response choices."
            )

        choice = choices[0]

        if not isinstance(choice, dict):
            raise RuntimeError(
                "OpenRouter returned an invalid choice."
            )

        message = choice.get("message", {})

        if not isinstance(message, dict):
            raise RuntimeError(
                "OpenRouter returned an invalid message."
            )

        answer = message.get("content")

        if isinstance(answer, list):

            answer = "".join(
                part.get("text", "")
                for part in answer
                if isinstance(part, dict)
                and isinstance(part.get("text"), str)
            )

        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError(
                "OpenRouter returned an empty response."
            )

        return answer.strip()