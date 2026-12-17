from backend.app.services.ai_provider import AIProvider
from backend.app.services.ai_engine import AIEngine


class ProviderManager:

    def __init__(self):
        self.providers = []

    def register_provider(
        self,
        provider: AIProvider,
        priority: int = 100
    ):
        self.providers.append({
            "provider": provider,
            "priority": priority
        })

        # Keep providers ordered by priority
        self.providers.sort(
            key=lambda item: item["priority"]
        )

    def get_providers(self):
        return [
            item["provider"]
            for item in self.providers
        ]

    def create_engine(self):
        providers = self.get_providers()

        if not providers:
            raise ValueError("No AI providers registered.")

        return AIEngine(providers)