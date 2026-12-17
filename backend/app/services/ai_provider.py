from abc import ABC, abstractmethod


class AIProvider(ABC):

    @abstractmethod
    def generate(self, messages: list[dict]) -> str:
        """
        Generate an AI response using the supplied messages.
        """
        pass