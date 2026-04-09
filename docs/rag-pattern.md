# RAG Pattern

## Pipeline stages

1. Ingest source artifacts
2. Extract normalized text
3. Clean and normalize content
4. Chunk content with metadata
5. Generate embeddings
6. Store vectors + metadata
7. Retrieve relevant chunks
8. Build grounded prompt
9. Return answer + citations

## Recommended module split

- `app/rag/ingestion.py`
- `app/rag/chunking.py`
- `app/rag/retriever.py`
- `app/rag/prompt_builder.py`
- `app/rag/pipeline.py`

## Response contract suggestion

```json
{
  "answer": "string",
  "citations": [
    { "source_id": "doc-123", "title": "Docs", "location": "p4", "score": 0.89 }
  ]
}
```
