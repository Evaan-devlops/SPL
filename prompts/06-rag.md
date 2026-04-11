# RAG Prompt

> **Required reading before implementing:** `rules/rag-rules.md` (detailed constraints), `docs/rag-pattern.md` (code shapes).

Design and implement RAG with explicit, replaceable stages:

1. Ingestion
- Define supported input sources (files, URLs, DB, APIs).
- Track ingestion job metadata (source, timestamp, status).

2. Extraction
- Convert source inputs to normalized text + metadata.
- Preserve source identity and section/page references.

3. Cleaning
- Apply deterministic cleanup rules (unicode normalization, whitespace, boilerplate stripping).
- Keep transformations auditable.

4. Chunking
- Use configurable chunk size and overlap.
- Support strategy selection by content type.

5. Embeddings
- Isolate embedding provider/model behind interface.
- Store embedding settings with index metadata.

6. Vector storage
- Keep vector DB adapter separate from business logic.
- Support collection/index naming conventions per environment.

7. Retrieval
- Separate retriever from prompt builder.
- Return scored chunks with metadata and source IDs.

8. Prompt building
- Build model-ready context with system/user instructions.
- Enforce token budget and deterministic context ordering.

9. Citations and metadata
- Include source attribution in final response.
- Return citation payload for UI rendering.

Minimum outputs:

- RAG pipeline module boundaries
- Config variables
- Retrieval response contract with citations
