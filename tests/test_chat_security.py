from unittest.mock import patch

import pytest

from backend.app.services.chat_service import (
    chat,
    contains_sensitive_information,
    STERLING_SYSTEM_PROMPT,
)


class FakeCloudProvider:

    def __init__(self):
        self.called = False
        self.received_messages = None

    def generate(self, messages):
        self.called = True
        self.received_messages = messages
        return "Cloud response"


class FakeLocalProvider:

    is_local = True

    def __init__(self, should_fail=False):
        self.called = False
        self.should_fail = should_fail
        self.received_messages = None

    def generate(self, messages):
        self.called = True
        self.received_messages = messages

        if self.should_fail:
            raise RuntimeError("Local provider failed")

        return "Local response"


class FakeEngine:

    def __init__(self, providers):
        self.providers = providers
        self.called = False
        self.received_messages = None

    def generate(self, messages, providers=None):

        self.called = True
        self.received_messages = messages

        selected_providers = (
            providers if providers is not None
            else self.providers
        )

        if not selected_providers:
            raise RuntimeError("No eligible providers.")

        for provider in selected_providers:
            return provider.generate(messages)

        raise RuntimeError("No provider available.")


# TEST 1: LOCAL FAILURE NEVER FALLS BACK TO CLOUD

@patch("backend.app.services.chat_service.add_message")
@patch("backend.app.services.chat_service.build_context")
def test_local_failure_never_falls_back_to_cloud(
    mock_context,
    mock_add_message
):

    mock_context.return_value = {
        "memories": [
            {
                "category": "private",
                "content": "Private information"
            }
        ],
        "messages": []
    }

    local = FakeLocalProvider(should_fail=True)
    cloud = FakeCloudProvider()

    engine = FakeEngine([cloud, local])

    with pytest.raises(RuntimeError):
        chat(
            db=None,
            user_id=1,
            conversation_id=1,
            user_message="Hello Sterling",
            ai_engine=engine
        )

    assert local.called is True
    assert cloud.called is False


# TEST 2: CLOUD RECEIVES PERSONALITY AND CURRENT MESSAGE ONLY

@patch("backend.app.services.chat_service.add_message")
@patch("backend.app.services.chat_service.build_context")
def test_cloud_receives_no_private_history(
    mock_context,
    mock_add_message
):

    mock_context.return_value = {
        "memories": [],
        "messages": []
    }

    cloud = FakeCloudProvider()
    engine = FakeEngine([cloud])

    chat(
        db=None,
        user_id=1,
        conversation_id=1,
        user_message="Explain Python.",
        ai_engine=engine
    )

    assert cloud.called is True

    assert cloud.received_messages == [
        {
            "role": "system",
            "content": STERLING_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": "Explain Python."
        }
    ]


# TEST 3: SENSITIVE MESSAGE STAYS LOCAL

@patch("backend.app.services.chat_service.add_message")
@patch("backend.app.services.chat_service.build_context")
def test_sensitive_message_stays_local(
    mock_context,
    mock_add_message
):

    mock_context.return_value = {
        "memories": [],
        "messages": []
    }

    local = FakeLocalProvider()
    cloud = FakeCloudProvider()

    engine = FakeEngine([cloud, local])

    chat(
        db=None,
        user_id=1,
        conversation_id=1,
        user_message="My password: secret123",
        ai_engine=engine
    )

    assert local.called is True
    assert cloud.called is False


# TEST 4: PRIVATE CONVERSATION HISTORY STAYS LOCAL

@patch("backend.app.services.chat_service.add_message")
@patch("backend.app.services.chat_service.build_context")
def test_conversation_history_stays_local(
    mock_context,
    mock_add_message
):

    mock_context.return_value = {
        "memories": [],
        "messages": [
            {
                "role": "user",
                "content": "My previous private question"
            }
        ]
    }

    local = FakeLocalProvider()
    cloud = FakeCloudProvider()

    engine = FakeEngine([cloud, local])

    chat(
        db=None,
        user_id=1,
        conversation_id=1,
        user_message="Continue our conversation.",
        ai_engine=engine
    )

    assert local.called is True
    assert cloud.called is False

    received_content = [
        message["content"]
        for message in local.received_messages
    ]

    assert "My previous private question" in received_content
    assert STERLING_SYSTEM_PROMPT in received_content


# TEST 5: EMPTY MESSAGE IS REJECTED

def test_empty_message_is_rejected():

    with pytest.raises(ValueError):
        chat(
            db=None,
            user_id=1,
            conversation_id=1,
            user_message="   ",
            ai_engine=None
        )


# TEST 6: EXCESSIVELY LONG MESSAGE IS REJECTED

def test_excessively_long_message_is_rejected():

    with pytest.raises(ValueError):
        chat(
            db=None,
            user_id=1,
            conversation_id=1,
            user_message="A" * 10001,
            ai_engine=None
        )


# TEST 7: MISSING LOCAL PROVIDER BLOCKS PRIVATE REQUEST

@patch("backend.app.services.chat_service.add_message")
@patch("backend.app.services.chat_service.build_context")
def test_missing_local_provider_blocks_private_request(
    mock_context,
    mock_add_message
):

    mock_context.return_value = {
        "memories": [
            {
                "category": "private",
                "content": "Private information"
            }
        ],
        "messages": []
    }

    cloud = FakeCloudProvider()
    engine = FakeEngine([cloud])

    with pytest.raises(RuntimeError):
        chat(
            db=None,
            user_id=1,
            conversation_id=1,
            user_message="Hello Sterling",
            ai_engine=engine
        )

    assert cloud.called is False


# TEST 8: PASSWORD IN STORED MEMORY STAYS LOCAL

@patch("backend.app.services.chat_service.add_message")
@patch("backend.app.services.chat_service.build_context")
def test_password_in_memory_stays_local(
    mock_context,
    mock_add_message
):

    mock_context.return_value = {
        "memories": [
            {
                "category": "private",
                "content": "My password: secret123"
            }
        ],
        "messages": []
    }

    local = FakeLocalProvider()
    cloud = FakeCloudProvider()

    engine = FakeEngine([cloud, local])

    chat(
        db=None,
        user_id=1,
        conversation_id=1,
        user_message="Hello Sterling",
        ai_engine=engine,
        allow_private_cloud=True
    )

    assert local.called is True
    assert cloud.called is False


# TEST 9: API KEY IN CONVERSATION HISTORY STAYS LOCAL

@patch("backend.app.services.chat_service.add_message")
@patch("backend.app.services.chat_service.build_context")
def test_api_key_in_history_stays_local(
    mock_context,
    mock_add_message
):

    mock_context.return_value = {
        "memories": [],
        "messages": [
            {
                "role": "user",
                "content": "My api_key: abcdef123456"
            }
        ]
    }

    local = FakeLocalProvider()
    cloud = FakeCloudProvider()

    engine = FakeEngine([cloud, local])

    chat(
        db=None,
        user_id=1,
        conversation_id=1,
        user_message="Continue our conversation.",
        ai_engine=engine,
        allow_private_cloud=True
    )

    assert local.called is True
    assert cloud.called is False


# TEST 10: PRIVATE CLOUD APPROVAL SHARES ONLY CURRENT MESSAGE

@patch("backend.app.services.chat_service.add_message")
@patch("backend.app.services.chat_service.build_context")
def test_private_cloud_approval_shares_only_current_message(
    mock_context,
    mock_add_message
):

    mock_context.return_value = {
        "memories": [
            {
                "category": "personal",
                "content": "Private memory"
            }
        ],
        "messages": [
            {
                "role": "user",
                "content": "Previous private conversation"
            }
        ]
    }

    cloud = FakeCloudProvider()
    engine = FakeEngine([cloud])

    chat(
        db=None,
        user_id=1,
        conversation_id=1,
        user_message="Explain Python.",
        ai_engine=engine,
        allow_private_cloud=True
    )

    assert cloud.called is True

    assert cloud.received_messages == [
        {
            "role": "system",
            "content": STERLING_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": "Explain Python."
        }
    ]

    received_content = str(cloud.received_messages)

    assert "Private memory" not in received_content
    assert "Previous private conversation" not in received_content


# TEST 11: SENSITIVE CURRENT MESSAGE BLOCKS CLOUD EVEN WITH APPROVAL

@patch("backend.app.services.chat_service.add_message")
@patch("backend.app.services.chat_service.build_context")
def test_sensitive_message_blocks_cloud_with_approval(
    mock_context,
    mock_add_message
):

    mock_context.return_value = {
        "memories": [],
        "messages": []
    }

    local = FakeLocalProvider()
    cloud = FakeCloudProvider()

    engine = FakeEngine([cloud, local])

    chat(
        db=None,
        user_id=1,
        conversation_id=1,
        user_message="My password: secret123",
        ai_engine=engine,
        allow_private_cloud=True
    )

    assert local.called is True
    assert cloud.called is False