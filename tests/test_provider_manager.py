from backend.app.services.provider_manager import ProviderManager
from backend.app.services.ollama_provider import OllamaProvider


def test_provider_registration():

    manager = ProviderManager()

    ollama = OllamaProvider()

    manager.register_provider(
        ollama,
        priority=4
    )

    providers = manager.get_providers()

    assert len(providers) == 1
    assert providers[0] is ollama

    print("Test 1: Provider registration - PASSED")


def test_provider_priority():

    manager = ProviderManager()

    ollama = OllamaProvider()

    class FakeProvider:

        def generate(self, messages):
            return "Fake response"

    fake = FakeProvider()

    manager.register_provider(ollama, priority=4)
    manager.register_provider(fake, priority=1)

    providers = manager.get_providers()

    assert providers[0] is fake
    assert providers[1] is ollama

    print("Test 2: Provider priority - PASSED")


def test_engine_creation():

    manager = ProviderManager()

    manager.register_provider(
        OllamaProvider(),
        priority=1
    )

    engine = manager.create_engine()

    assert engine is not None

    print("Test 3: AI Engine creation - PASSED")


if __name__ == "__main__":

    test_provider_registration()
    test_provider_priority()
    test_engine_creation()

    print("\nPROVIDER MANAGER TESTS COMPLETED!")