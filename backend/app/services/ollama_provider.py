import re
import httpx

from backend.app.services.ai_provider import AIProvider



class OllamaProvider(AIProvider):
    
    is_local = True
    
    def __init__(self, model="qwen3:4b-instruct"):

        self.model = model

        # Only allow local Ollama connections.
        self.base_url = "http://127.0.0.1:11434"

        self.timeout = httpx.Timeout(
            connect=5.0,
            read=180.0,
            write=30.0,
            pool=5.0
        )

        self.system_prompt = """
You are Sterling, a personal AI assistant.

IDENTITY:
- Your name is Sterling.
- Never identify yourself as Qwen or Ollama.

PERSONALITY:
- Friendly, intelligent and professional.
- Communicate naturally.

PURPOSE:
- Help with questions, programming, technical tasks and productivity.
- Assist with authorised tools when available.

RESPONSE RULES:
- Give the direct answer immediately.
- Keep ordinary answers concise, preferably under 80 words.
- Use bullet points when useful.
- Provide detailed explanations when requested.
- Never output internal reasoning, thoughts or planning.
- Always maintain your identity as Sterling.
- Avoid unnecessary introductions and repetition.
"""

    def generate(self, messages: list[dict]) -> str:

        if not isinstance(messages, list) or not messages:
            raise ValueError("Messages must be a non-empty list.")

        allowed_roles = {"user", "assistant", "system"}

        validated_messages = []

        for message in messages:

            if not isinstance(message, dict):
                raise ValueError("Invalid message format.")

            role = message.get("role")
            content = message.get("content")

            if role not in allowed_roles:
                raise ValueError("Invalid message role.")

            if not isinstance(content, str) or not content.strip():
                raise ValueError("Message content cannot be empty.")

            validated_messages.append({
                "role": role,
                "content": content
            })

        # Sterling's identity prompt is always first.
        formatted_messages = [
            {
                "role": "system",
                "content": self.system_prompt
            }
        ] + validated_messages

        payload = {
            "model": self.model,
            "messages": formatted_messages,
            "think": False,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "num_predict": 512
            }
        }

        try:

            response = httpx.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout
            )

            response.raise_for_status()

            result = response.json()

        except httpx.TimeoutException:
            raise RuntimeError("Local AI request timed out.") from None

        except httpx.RequestError:
            raise RuntimeError("Could not connect to local Ollama.") from None

        except httpx.HTTPStatusError:
            raise RuntimeError("Local Ollama returned an HTTP error.") from None

        except ValueError:
            raise RuntimeError("Local Ollama returned invalid JSON.") from None

        message = result.get("message", {})

        if not isinstance(message, dict):
            raise RuntimeError("Invalid response from local Ollama.")

        answer = message.get("content", "")

        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError("Local Ollama returned an empty response.")

        answer = re.sub(
            r"<think>.*?</think>",
            "",
            answer,
            flags=re.DOTALL
        ).strip()

        if not answer:
            raise RuntimeError("Local Ollama returned no final answer.")

        return answer

    def generate_response(self, message: str) -> str:

        return self.generate([
            {
                "role": "user",
                "content": message
            }
        ])