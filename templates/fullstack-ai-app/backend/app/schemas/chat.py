from pydantic import BaseModel, Field


class Citation(BaseModel):
    source_id: str
    title: str | None = None
    location: str | None = None
    score: float | None = None


class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=8000)


class ChatResponse(BaseModel):
    answer: str
    citations: list[Citation] = []
