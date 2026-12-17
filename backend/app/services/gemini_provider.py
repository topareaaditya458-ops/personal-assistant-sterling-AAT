import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from backend.app.services.ai_provider import AIProvider

load_dotenv()


class GeminiProvider(AIProvider):

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing from .env")

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.8-flash"
        )

        self.client = genai.Client(api_key=api_key)

    def generate(self, messages: list[dict]) -> str:

        system_instruction = None
        conversation = []

        for message in messages:
            role = message["role"]
            content = message["content"]

            if role == "system":
                system_instruction = (
                    f"{system_instruction}\n{content}"
                    if system_instruction
                    else content
                )

            elif role == "assistant":
                conversation.append({
                    "role": "model",
                    "parts": [{"text": content}]
                })

            elif role == "user":
                conversation.append({
                    "role": "user",
                    "parts": [{"text": content}]
                })

        if not conversation:
            raise ValueError("Gemini requires at least one user message.")

        # Sterling's independent identity
        identity_instruction = """
You are Sterling, an independent personal AI assistant.

IDENTITY RULES:
- Your name is Sterling.
- You are not Google Gemini, ChatGPT, or any other AI product.
- You must never claim that you were created, built, or developed by Google
  or another AI provider.
- Google Gemini is simply an underlying AI engine currently powering you.
- Your identity remains Sterling regardless of which AI provider is active.
- If asked who you are, identify yourself simply as Sterling.
- Do not unnecessarily reveal or discuss your underlying AI provider.
"""

        system_instruction = (
            f"{identity_instruction}\n{system_instruction}"
            if system_instruction
            else identity_instruction
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=conversation,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.3,
                max_output_tokens=1024
            )
        )

        # Extract visible text from response candidates.
        output_parts = []

        for candidate in response.candidates or []:
            if candidate.content and candidate.content.parts:
                for part in candidate.content.parts:
                    if part.text:
                        output_parts.append(part.text)

        output = "\n".join(output_parts).strip()

        if not output:
            finish_reason = None

            if response.candidates:
                finish_reason = response.candidates[0].finish_reason

            prompt_feedback = response.prompt_feedback

            block_reason = (
                prompt_feedback.block_reason
                if prompt_feedback
                else None
            )

            usage = response.usage_metadata
            token_info = None

            if usage:
                token_info = {
                    "prompt_tokens": usage.prompt_token_count,
                    "candidate_tokens": usage.candidates_token_count,
                    "thoughts_tokens": usage.thoughts_token_count,
                }

            raise RuntimeError(
                "Gemini returned no usable text. "
                f"Finish reason: {finish_reason}. "
                f"Block reason: {block_reason}. "
                f"Token usage: {token_info}."
            )

        return output