from backend.app.services.ai_provider import AIProvider


class AIEngine:

    def __init__(self, providers: list[AIProvider]):

        if not providers:
            raise ValueError("At least one AI provider is required.")

        self.providers = providers

    def generate(self, messages: list[dict], providers=None):

        selected_providers = (
            providers if providers is not None
            else self.providers
        )

        if not selected_providers:
            raise RuntimeError("No eligible AI providers available.")

        for provider in selected_providers:

            try:

                response = provider.generate(messages)

                if isinstance(response, str) and response.strip():
                    return response.strip()

            except Exception:
                # Do not expose provider errors or request contents.
                continue

        raise RuntimeError(
            "All eligible AI providers failed to generate a response."
        )