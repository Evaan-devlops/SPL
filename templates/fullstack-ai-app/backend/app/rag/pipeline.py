from app.schemas.chat import Citation


class RAGPipeline:
    def retrieve(self, query: str) -> tuple[str, list[Citation]]:
        # Placeholder retrieval output.
        context = f"Retrieved context for: {query}"
        citations = [
            Citation(source_id="sample-doc", title="Sample Doc", location="section-1", score=0.75)
        ]
        return context, citations
