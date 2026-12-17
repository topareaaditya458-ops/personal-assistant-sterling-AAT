import pytest

from backend.app.services.intelligent_router import IntelligentRouter


class FakeGeminiProvider:
    model = "gemini-test"

    def generate(self, messages):
        return "Gemini response"


class FakeUltraProvider:
    model = "nvidia/nemotron-3-ultra-550b-a55b:free"

    def generate(self, messages):
        return "Ultra response"


class FakeLightningProvider:
    model = "nvidia/nemotron-3.5-lightning:free"

    def generate(self, messages):
        return "Lightning response"


class FakeMuseProvider:
    model = "meta/muse-ember-1.1:free"

    def generate(self, messages):
        return "Muse response"


class FakeFlintProvider:
    model = "recursive/flint-v1.1:free"

    def generate(self, messages):
        return "Flint response"


class FakeLocalProvider:
    is_local = True
    model = "qwen3:4b-instruct"

    def generate(self, messages):
        return "Local response"


@pytest.fixture
def router():

    providers = [
        FakeGeminiProvider(),
        FakeUltraProvider(),
        FakeLightningProvider(),
        FakeLocalProvider(),
        FakeMuseProvider(),
        FakeFlintProvider()
    ]

    return IntelligentRouter(providers)


def test_general_question_prefers_lightning(router):

    result = router.route(
        user_message="What is Python?",
        messages=[
            {"role": "user", "content": "What is Python?"}
        ]
    )

    assert result["task"] == "general"
    assert isinstance(result["providers"][0], FakeLightningProvider)


def test_complex_reasoning_prefers_ultra(router):

    result = router.route(
        user_message="Analyze this complex architecture and evaluate its trade-offs.",
        messages=[
            {
                "role": "user",
                "content": "Analyze this complex architecture and evaluate its trade-offs."
            }
        ]
    )

    assert result["task"] == "reasoning"
    assert isinstance(result["providers"][0], FakeUltraProvider)


def test_writing_task_prefers_gemini(router):

    result = router.route(
        user_message="Draft a professional email for my professor.",
        messages=[
            {
                "role": "user",
                "content": "Draft a professional email for my professor."
            }
        ]
    )

    assert result["task"] == "writing"
    assert isinstance(result["providers"][0], FakeGeminiProvider)


def test_debugging_prefers_flint(router):

    result = router.route(
        user_message="Debug this Python traceback and fix the error.",
        messages=[
            {
                "role": "user",
                "content": "Debug this Python traceback and fix the error."
            }
        ]
    )

    assert result["task"] == "debugging"
    assert isinstance(result["providers"][0], FakeFlintProvider)


def test_coding_prefers_flint(router):

    result = router.route(
        user_message="Implement a Python function to sort a list.",
        messages=[
            {
                "role": "user",
                "content": "Implement a Python function to sort a list."
            }
        ]
    )

    assert result["task"] == "coding"
    assert isinstance(result["providers"][0], FakeFlintProvider)


def test_agent_execution_prefers_muse(router):

    result = router.route(
        user_message="Automate this task using your tools.",
        messages=[
            {
                "role": "user",
                "content": "Automate this task using your tools."
            }
        ]
    )

    assert result["task"] == "agent"
    assert isinstance(result["providers"][0], FakeMuseProvider)


def test_private_context_uses_local_only(router):

    result = router.route(
        user_message="What do you remember about me?",
        messages=[
            {
                "role": "system",
                "content": "Private user memory."
            },
            {
                "role": "user",
                "content": "What do you remember about me?"
            }
        ],
        has_private_context=True
    )

    assert result["privacy"] == "private"
    assert len(result["providers"]) == 1
    assert isinstance(result["providers"][0], FakeLocalProvider)


def test_password_blocks_cloud(router):

    result = router.route(
        user_message="My password: secret123",
        messages=[
            {
                "role": "user",
                "content": "My password: secret123"
            }
        ]
    )

    assert result["privacy"] == "sensitive"
    assert len(result["providers"]) == 1
    assert isinstance(result["providers"][0], FakeLocalProvider)


def test_api_key_blocks_cloud(router):

    result = router.route(
        user_message="api_key: abc123",
        messages=[
            {
                "role": "user",
                "content": "api_key: abc123"
            }
        ]
    )

    assert result["privacy"] == "sensitive"

    assert all(
        getattr(provider, "is_local", False)
        for provider in result["providers"]
    )


def test_private_cloud_requires_explicit_approval(router):

    result = router.route(
        user_message="Remember my project details.",
        messages=[
            {
                "role": "system",
                "content": "Private project memory."
            },
            {
                "role": "user",
                "content": "Remember my project details."
            }
        ],
        has_private_context=True,
        allow_private_cloud=True
    )

    assert result["privacy"] == "approved"
    assert len(result["providers"]) == 6


def test_general_provider_order(router):

    result = router.route(
        user_message="Explain machine learning.",
        messages=[
            {
                "role": "user",
                "content": "Explain machine learning."
            }
        ]
    )

    provider_names = [
        provider.__class__.__name__
        for provider in result["providers"]
    ]

    assert provider_names == [
        "FakeLightningProvider",
        "FakeGeminiProvider",
        "FakeUltraProvider",
        "FakeLocalProvider",
        "FakeMuseProvider",
        "FakeFlintProvider"
    ]


def test_invalid_message_rejected(router):

    with pytest.raises(ValueError):

        router.route(
            user_message=None,
            messages=[]
        )