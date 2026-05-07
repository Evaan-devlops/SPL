# Performance Rules

Load this file when: writing DB queries, LLM service calls, embedding pipelines, or any operation called on every request.

---

## 0. Database — postgres.js (Fastify/Bun stack)

postgres.js uses prepared statements by default and pools connections automatically.

```typescript
// BAD — N+1: one query per item in a loop
for (const id of securityIds) {
  const row = await sql`SELECT * FROM stock_list WHERE security_id = ${id}`
}

// GOOD — single query with ANY array
const rows = await sql`SELECT * FROM stock_list WHERE security_id = ANY(${securityIds})`

// GOOD — batch insert
await sql`INSERT INTO candles_30s ${sql(candles, "security_id", "exchange", "open", "high", "low", "close", "candle_time")}`

// GOOD — upsert
await sql`
  INSERT INTO candles_30s (security_id, exchange, open, high, low, close, candle_time)
  VALUES (${c.securityId}, ${c.exchange}, ${c.open}, ${c.high}, ${c.low}, ${c.close}, ${c.candleTime})
  ON CONFLICT (security_id, exchange, candle_time) DO UPDATE
  SET open = EXCLUDED.open, high = EXCLUDED.high, low = EXCLUDED.low, close = EXCLUDED.close
`
```

Rules:
- Never build SQL strings with interpolation — always use tagged template literals.
- For bulk inserts: use `sql(array, ...columns)` helper — not a loop of individual inserts.
- Use `ANY(${array})` for IN-style queries on arrays.
- Configure pool size explicitly: `postgres(url, { max: 20, idle_timeout: 30 })`.
- Use transactions for multi-statement writes: `await sql.begin(sql => [...])`.

---

## 1. Database — prevent N+1 queries (SQLAlchemy/Python)

An N+1 occurs when a loop triggers one query per item instead of one query for all items.

```python
# BAD — N+1: one query per user
for user in users:
    profile = db.query(Profile).filter_by(user_id=user.id).first()

# GOOD — one query with eager load
users = db.query(User).options(selectinload(User.profile)).all()
```

Rules:
- Never query inside a loop. Load relationships with `selectinload` or `joinedload`.
- Use `db.query(...).all()` in bulk — not repeated `.first()` calls in iteration.
- Log slow queries in development: enable SQLAlchemy `echo=True` locally, check for repeated patterns.
- For paginated endpoints: always apply `.limit()` and `.offset()` — never load unbounded result sets.

---

## 2. LLM calls — batch and stream

LLM calls are the most expensive operation in the stack. Treat every call as a scarce resource.

```python
# BAD — sequential LLM calls when batching is possible
results = []
for doc in documents:
    result = await provider.complete(doc.text)
    results.append(result)

# GOOD — single batched call (when provider supports it)
results = await provider.complete_batch([doc.text for doc in documents])
```

Rules:
- Never call the LLM in a loop when a single batch call is possible.
- Always stream responses to the client — never buffer the full response before sending.
- Set explicit `max_tokens` on every LLM call — never rely on provider defaults.
- Log token usage per call: `prompt_tokens`, `completion_tokens`, `total_tokens`.
- Enforce a request-level token budget: reject inputs that would exceed your context limit before calling the provider.

---

## 3. Caching

### LLM response caching
- Cache responses for identical (prompt, model, temperature=0) inputs with a TTL.
- Use Redis or an in-memory cache — not the database.
- Cache key: `sha256(model + system_prompt + user_message)`.
- Do not cache streaming responses or responses with `temperature > 0`.

### Embedding caching
- Embeddings for the same content never change — cache them permanently.
- Store embeddings in the vector store or DB alongside the source content.
- Before embedding: check if a stored embedding already exists for that content hash.
- Never re-embed content you have already embedded.

### API response caching
- Cache expensive read-only endpoints (e.g. document list, config) with short TTL.
- Use `Cache-Control` headers on responses the frontend can cache.
- Invalidate cache on write — never serve stale data after a mutation.

---

## 4. Async — use it correctly

```python
# BAD — blocking the event loop with CPU-bound work
@router.get("/process")
async def process():
    result = heavy_cpu_computation(data)  # blocks all other requests

# GOOD — offload to thread pool
@router.get("/process")
async def process():
    result = await asyncio.get_event_loop().run_in_executor(None, heavy_cpu_computation, data)
```

Rules:
- `async def` for I/O-bound work (DB queries, HTTP calls, file reads).
- CPU-bound work in async routes must use `run_in_executor` — never block the event loop.
- Do not use `time.sleep()` in async code — use `await asyncio.sleep()`.
- Configure DB connection pool: `pool_size=10`, `max_overflow=20` — never use defaults in production.

---

## 5. Frontend — prevent wasted renders and requests

**API call deduplication:**
- React Query deduplicates identical query keys automatically — use consistent keys.
- Never call the same endpoint from two sibling components — lift the query to a shared parent or hook.
- Debounce user input that triggers API calls: minimum 300ms before firing.

```typescript
// BAD — fires on every keystroke
<input onChange={(e) => searchApi(e.target.value)} />

// GOOD — debounced
const debouncedSearch = useDebouncedCallback(searchApi, 300)
<input onChange={(e) => debouncedSearch(e.target.value)} />
```

**Re-render prevention:**
- Wrap expensive pure components in `React.memo()` when they receive stable props but render often.
- Stabilize callbacks with `useCallback` only when passed to memoized children — not by default everywhere.
- Use narrow Zustand selectors — components subscribe only to the slice they need, not the whole store.

**No polling when push is available:**
- Use SSE or WebSocket for server-pushed updates — never poll an endpoint on an interval.
- If polling is unavoidable: minimum 30s interval, stop when component unmounts.

---

## 6. RAG / retrieval pipeline

- Limit `top_k` retrieved chunks to what the LLM can meaningfully use (typically 5–10).
- Rank and filter chunks before sending — do not dump all retrieved content into the prompt.
- Chunk size matters: too small = loss of context, too large = wasted tokens. Test empirically.
- Use provider prompt caching (Anthropic cache_control, OpenAI prompt caching) for static system prompts — significant cost saving on repeated calls.
- Retrieval latency budget: if vector search + reranking exceeds 2s, parallelize or reduce candidates.

---

## Done criteria

- [ ] No DB queries inside loops — relationships loaded with `selectinload`/`joinedload`
- [ ] LLM calls batched where provider supports it
- [ ] All LLM responses streamed — no full-response buffering
- [ ] `max_tokens` set explicitly on every LLM call
- [ ] Token usage logged per LLM call
- [ ] Embeddings cached — no re-embedding of existing content
- [ ] CPU-bound work in async routes uses `run_in_executor`
- [ ] DB connection pool configured explicitly
- [ ] Frontend: debounce on user-input-triggered API calls
- [ ] Frontend: no polling when SSE/WebSocket is available
- [ ] RAG: `top_k` bounded, prompt caching enabled for static system prompts
