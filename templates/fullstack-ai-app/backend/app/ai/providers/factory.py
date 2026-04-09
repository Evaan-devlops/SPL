from app.ai.providers.base import AIProvider
from app.ai.providers.openai_provider import OpenAIProvider
from app.core.settings import settings


def get_provider() -> AIProvider:
    if settings.ai_provider == "openai":
        return OpenAIProvider(model=settings.ai_model)
    return OpenAIProvider(model=settings.ai_model)
