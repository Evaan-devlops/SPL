# RAG Rules

1. Configurable chunking
- Chunk size and overlap must be config-driven.
- Do not hardcode chunking values deep in pipeline code.

2. Metadata preservation
- Keep source metadata through ingestion, embedding, and retrieval.
- Include source ID and section/page markers when available.

3. Embedding model separation
- Keep embedding provider/model access behind an adapter.
- RAG pipeline should depend on interface, not SDK specifics.

4. Retriever separation
- Retrieval logic should be separate from vector store client internals.
- Support substituting retriever strategies without rewriting pipeline.

5. Prompt builder separation
- Build LLM prompt context in a dedicated prompt-builder module.
- Keep retrieval results and prompt assembly independently testable.

6. Source attribution support
- Retrieval response should carry citation-ready metadata.
- Final answer payload should support rendering source references in UI.
