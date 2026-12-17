import re


class IntelligentRouter:

    SENSITIVE_PATTERNS = [
        r"(?i)password\s*[:=]\s*\S+",
        r"(?i)api[_-]?key\s*[:=]\s*\S+",
        r"(?i)secret\s*[:=]\s*\S+",
        r"(?i)access[_-]?token\s*[:=]\s*\S+",
        r"(?i)bearer\s+[a-zA-Z0-9._-]+",
        r"-----BEGIN .*PRIVATE KEY-----",
        r"\bsk-[a-zA-Z0-9_-]{16,}\b",
    ]

    def __init__(self, providers):
        self.providers = providers

    @classmethod
    def contains_sensitive_information(cls, text):

        if not isinstance(text, str):
            return True

        return any(
            re.search(pattern, text)
            for pattern in cls.SENSITIVE_PATTERNS
        )

    def classify_task(self, message):

        text = message.lower().strip()

        # Debugging tasks
        if any(word in text for word in [
            "debug", "debugging", "traceback", "exception",
            "error", "bug", "not working", "fix this code",
            "fix this error", "diagnose this issue"
        ]):
            return "debugging"

        # Complex reasoning
        if any(word in text for word in [
            "analyze", "analyse", "evaluate", "architecture",
            "trade-off", "step by step", "complex reasoning",
            "compare", "reason through", "design decision"
        ]):
            return "reasoning"

        # Writing tasks
        if any(word in text for word in [
            "write an email", "draft", "rewrite", "proofread",
            "essay", "caption", "report", "summarize", "summary"
        ]):
            return "writing"

        # Coding tasks
        if any(word in text for word in [
            "write code", "implement", "create a function",
            "create a class", "write a program", "write a script",
            "solve this algorithm", "build an application",
            "debug a codebase"
        ]):
            return "coding"

        # Agent execution tasks
        if any(word in text for word in [
            "execute this workflow", "perform these steps",
            "automate this task", "use your tools",
            "complete this workflow", "run this task",
            "agent workflow", "orchestrate these tasks"
        ]):
            return "agent"

        return "general"

    def get_provider_type(self, provider):

        if getattr(provider, "is_local", False):
            return "local"

        return "cloud"

    def get_provider_model(self, provider):

        return getattr(provider, "model", "").lower()

    def get_provider_name(self, provider):

        return provider.__class__.__name__.lower()

    def get_provider_score(self, provider, task):

        name = self.get_provider_name(provider)
        model = self.get_provider_model(provider)

        if self.get_provider_type(provider) == "local":
            return 50

        # Debugging
        if task == "debugging":

            if "flint" in model:
                return 100

            if "ultra" in model:
                return 90

            if "gemini" in name:
                return 80

            if "lightning" in model:
                return 60

            if "muse" in model:
                return 50

        # Coding
        if task == "coding":

            if "flint" in model:
                return 100

            if "ultra" in model:
                return 90

            if "gemini" in name:
                return 80

            if "muse" in model:
                return 70

            if "lightning" in model:
                return 60

        # Complex reasoning
        if task == "reasoning":

            if "ultra" in model:
                return 100

            if "gemini" in name:
                return 80

            if "lightning" in model:
                return 60

            if "muse" in model:
                return 50

        # Writing
        if task == "writing":

            if "gemini" in name:
                return 100

            if "lightning" in model:
                return 80

            if "ultra" in model:
                return 70

        # Agent execution
        if task == "agent":

            if "muse" in model:
                return 100

            if "lightning" in model:
                return 85

            if "ultra" in model:
                return 70

            if "gemini" in name:
                return 60

            if "flint" in model:
                return 50

        # General questions
        if task == "general":

            if "lightning" in model:
                return 100

            if "gemini" in name:
                return 90

            if "ultra" in model:
                return 75

        return 40

    def route(
        self,
        user_message,
        messages,
        has_private_context=False,
        allow_private_cloud=False
    ):

        if not isinstance(user_message, str):
            raise ValueError("Invalid user message.")

        if not isinstance(messages, list) or not messages:
            raise ValueError("Invalid message list.")

        combined_content = "\n".join(
            message.get("content", "")
            for message in messages
            if isinstance(message, dict)
            and isinstance(message.get("content"), str)
        )

        task = self.classify_task(user_message)

        # Sensitive information must never reach cloud providers.
        if self.contains_sensitive_information(combined_content):
            return {
                "task": task,
                "privacy": "sensitive",
                "providers": [
                    provider for provider in self.providers
                    if self.get_provider_type(provider) == "local"
                ]
            }

        # Private context stays local without explicit approval.
        if has_private_context and not allow_private_cloud:
            return {
                "task": task,
                "privacy": "private",
                "providers": [
                    provider for provider in self.providers
                    if self.get_provider_type(provider) == "local"
                ]
            }

        eligible_providers = sorted(
            self.providers,
            key=lambda provider: self.get_provider_score(
                provider, task
            ),
            reverse=True
        )

        return {
            "task": task,
            "privacy": "approved" if has_private_context else "standard",
            "providers": eligible_providers
        }