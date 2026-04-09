from app.ai.providers.base import AIProvider


class OpenAIProvider(AIProvider):
    def __init__(self, model: str) -> None:
        self.model = model

    def generate_text(self, prompt: str) -> str:
        # Replace this with real OpenAI SDK integration.
        return f"[{self.model}] Echo: {prompt}"
