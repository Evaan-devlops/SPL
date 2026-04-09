from app.ai.providers.factory import get_provider
from app.schemas.chat import ChatRequest, ChatResponse


class ChatService:
    def run(self, payload: ChatRequest) -> ChatResponse:
        provider = get_provider()
        answer = provider.generate_text(payload.prompt)
        return ChatResponse(answer=answer, citations=[])
