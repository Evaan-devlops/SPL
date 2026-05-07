# Bun + Fastify Backend Architecture Rules

Applies to every Bun + Fastify + TypeScript backend built with SPL.
Full implementation reference: `docs/fastify-bun-pattern.md`.

---

## The separation model

```
ts-backend/src/
  config/
    config.ts             — all process.env access; Zod validation at startup; fail fast
    logger.ts             — pino instance, exported; never create another logger
  db/
    pool.ts               — postgres.js sql client, exported as `sql`
    migrations.ts         — apply SQL migrations in order at startup
  migrations/             — plain SQL files, numbered
  domain/
    types.ts              — pure TypeScript domain types; no I/O, no DB; AppError lives here
  api/
    server.ts             — Fastify factory function (never a module-level singleton)
    routes.ts             — register all handlers onto the app
    middleware/
      request-id.ts
      access-log.ts
      error-handler.ts
      auth.ts
    handlers/             — one file per route group; thin handlers only
    schemas/              — Zod schemas matching each handler's request/response
  services/               — business logic, orchestration, external API calls
  repositories/           — postgres.js queries; never in services directly
  hub/                    — WebSocket fan-out for dashboard clients
  workers/                — supervised background workers
  tests/
```

**Why feature-grouped is NOT used here:**
This backend has deep cross-cutting concerns (market feed → candle builder → strategy engine → hub). Flat domain layers (`services/`, `repositories/`, `handlers/`) are cleaner than feature folders that would share too much state. If a feature is truly isolated (e.g. auth), it may have a subfolder, but the default is flat per layer.

---

## 1. Config (config.ts) — centralized, validated at startup

All `process.env` access lives in `src/config/config.ts`. No exceptions.

```typescript
const ConfigSchema = z.object({
  DATABASE_URL: z.string().min(1),   // required — no default
  JWT_SECRET: z.string().min(1),     // required — no default
  PORT: z.string().default("8080"),
  ENV: z.enum(["development", "production"]).default("development"),
})

function loadConfig() {
  const result = ConfigSchema.safeParse(process.env)
  if (!result.success) {
    const missing = result.error.issues.map(i => i.path.join(".")).join(", ")
    throw new Error(`Missing required config: ${missing}`)
  }
  return result.data
}

export const config = loadConfig()
```

Rules:
- No `process.env` outside `config.ts`.
- Required vars have no Zod default — `safeParse` fails if missing — startup crashes with a clear message.
- Optional vars have explicit defaults in the schema.
- No hardcoded URLs, timeouts, or credentials in services or handlers.
- `config` is a plain exported object — not a class, not a singleton with lazy init.

---

## 2. Server factory — no module-level singletons

`buildServer(deps: AppDeps)` returns a configured Fastify instance.
It is called once in `main.ts`. Never exported as a live instance.

```typescript
export function buildServer(deps: AppDeps): FastifyInstance {
  const app = Fastify({ logger: false, disableRequestLogging: true })
  addRequestId(app)
  addAccessLog(app)
  addErrorHandler(app)
  registerRoutes(app, deps)
  return app
}
```

Rules:
- `buildServer` receives all dependencies — no imports of singletons inside.
- Middleware registered in order: request-id → access-log → error-handler.
- `registerRoutes` passes `deps` down to each handler file.
- Tests instantiate a fresh server via `buildServer(mockDeps)` — no shared state between test suites.

---

## 3. Route handlers — thin, schema-validated

```typescript
// handlers/stocks.ts
export function registerStocksRoutes(app: FastifyInstance, service: StockService): void {
  app.get("/api/stocks/search", {
    schema: {
      querystring: StockSearchQuerySchema,
      response: { 200: StocksResponseSchema },
    },
  }, async (req, reply) => {
    const { q, limit } = req.query as z.infer<typeof StockSearchQuerySchema>
    return reply.send(await service.search(q, limit))
  })
}
```

Rules:
- Handlers do exactly: parse input (Fastify schema handles this) → call service → `return reply.send(result)`.
- No `try/catch` in handlers — `setErrorHandler` handles everything.
- No business logic in handlers.
- `return reply.send(...)` always — never `reply.send()` without return.
- All routes have `schema: { response: { 200: ... } }` — no untyped responses.
- URL prefix `/api` set in the route string directly — no per-file prefix via `.register()` unless grouping requires it.

---

## 4. Zod schemas — at every boundary

```typescript
// schemas/order.schema.ts
export const OrderBodySchema = z.object({
  securityId: z.number().int().positive(),
  exchange: z.string().min(1).max(10),
  tradingSymbol: z.string().min(1).max(50),
  actionCode: z.enum(["CHIP_IN", "ASSURED_PROFIT", "STOP_LOSS"]),
  quantity: z.number().int().min(1),
  price: z.number().nonnegative().default(0),
})
```

Rules:
- One schema file per handler group (`stocks.schema.ts`, `order.schema.ts`, etc.).
- Schemas define both request validation and response serialization.
- Use `z.coerce.number()` for query/path params (HTTP delivers strings).
- Shared domain types in `domain/types.ts` — not duplicated across schema files.
- Validate external API responses (Dhan API payloads) through Zod schemas at the integration boundary.

---

## 5. Services — business logic and orchestration

```typescript
// services/order.service.ts
export class OrderService {
  constructor(
    private readonly repo: OrderRepo,
    private readonly executor: Executor,
    private readonly subManager: SubscriptionManager,
  ) {}

  async placeOrder(intent: OrderIntent): Promise<OrderResult> {
    const intentId = await this.repo.createIntent(intent)
    try {
      const order = await this.executor.placeOrder({ ...intent, intentId })
      await this.repo.updateIntentStatus(intentId, "submitted")
      await this.subManager.subscribe(intent.securityId, intent.exchange, intent.tradingSymbol)
      return { intentId, status: order.status, executionMode: this.executor.mode }
    } catch (err) {
      logger.error({ err, intentId }, "order placement failed")
      await this.repo.updateIntentStatus(intentId, "rejected")
      throw new AppError(502, "Order placement failed. Please try again.")
    }
  }
}
```

Rules:
- All business logic, orchestration, and external calls in services.
- Services catch low-level errors from repos/external calls, log with structured context, throw `AppError`.
- Never let raw DB errors, postgres.js errors, or SDK errors bubble up to handlers.
- Constructor receives all dependencies — no `new` inside service methods.
- A service must never call another service. Shared logic goes to `src/lib/`.

---

## 6. Repositories (postgres.js)

```typescript
// repositories/stock.repo.ts
export class StockRepo {
  constructor(private readonly sql: Sql) {}

  async search(query: string, limit: number): Promise<Stock[]> {
    return this.sql<Stock[]>`
      SELECT security_id AS "securityId", trading_symbol AS "tradingSymbol",
             exchange, instrument_name AS "instrumentName", full_name AS "fullName"
      FROM stock_list
      WHERE to_tsvector('simple', trading_symbol || ' ' || full_name) @@ plainto_tsquery('simple', ${query})
         OR trading_symbol ILIKE ${'%' + query + '%'}
      ORDER BY trading_symbol
      LIMIT ${limit}
    `
  }
}
```

Rules:
- All queries use postgres.js tagged template literals — never string concatenation or interpolation.
- No business logic in repositories.
- Repositories receive `sql: Sql` in constructor — never create their own connection.
- Column aliases in SQL use camelCase `AS "fieldName"` to match TypeScript types.
- Idempotent writes use `ON CONFLICT DO UPDATE` or `ON CONFLICT DO NOTHING` — never check-then-insert.

---

## 7. Error handling — AppError + global handler

```typescript
// domain/types.ts
export class AppError extends Error {
  constructor(
    public readonly statusCode: number,
    message: string,
    public readonly code?: string,
  ) {
    super(message)
    this.name = "AppError"
  }
}
```

```typescript
// middleware/error-handler.ts
app.setErrorHandler((err, req, reply) => {
  if (err instanceof AppError) {
    return reply.status(err.statusCode).send({ error: err.message, code: err.code })
  }
  if (err.validation) {
    return reply.status(400).send({ error: err.message })
  }
  logger.error({ err, reqId: req.id }, "unhandled error")
  const msg = config.ENV === "development" ? err.message : "An unexpected error occurred."
  return reply.status(500).send({ error: msg })
})
```

Rules:
- All services throw `AppError` for expected failures (not found, conflict, upstream failure).
- Global handler is the only place that produces 500 responses.
- `DEBUG` equivalent: in `development`, the real error message is returned; in `production`, generic message only.
- Standard error shape: `{ "error": string, "code"?: string }` — no `detail` wrapper (unlike FastAPI).

---

## 8. WebSocket hub

```typescript
// hub/hub.ts
export class Hub {
  private clients = new Set<WebSocket>()

  register(ws: WebSocket): void {
    this.clients.add(ws)
    ws.on("close", () => this.clients.delete(ws))
  }

  broadcast(msg: ActionMessage): void {
    const payload = JSON.stringify(msg)
    for (const client of this.clients) {
      if (client.readyState === WebSocket.OPEN) {
        client.send(payload)
      }
    }
  }
}
```

Rules:
- Hub is a class — not a module-level singleton.
- `broadcast` is fire-and-forget — no await, no error propagation per client.
- WebSocket message types are discriminated unions: `{ type: "action" | "error" | "heartbeat", ... }`.
- Hub clients are cleaned up on `close` event — no memory leak.

---

## 9. Worker supervision

```typescript
// workers/supervisor.ts
export class Supervisor {
  private workers: Worker[] = []

  add(worker: Worker): void {
    this.workers.push(worker)
  }

  async start(signal: AbortSignal): Promise<void> {
    await Promise.all(this.workers.map(w => this.supervise(w, signal)))
  }

  private async supervise(worker: Worker, signal: AbortSignal): Promise<void> {
    let attempt = 0
    while (!signal.aborted) {
      try {
        await worker.run(signal)
        return  // clean exit
      } catch (err) {
        if (signal.aborted) return
        attempt++
        const delay = Math.min(1000 * 2 ** attempt, 30_000)
        logger.warn({ worker: worker.name, err, attempt, delay }, "worker crashed — restarting")
        await new Promise(r => setTimeout(r, delay))
      }
    }
  }
}
```

Rules:
- Workers receive an `AbortSignal` — never use `process.exit()` inside a worker.
- `run()` returns on clean shutdown (signal aborted) — throws on error.
- Supervisor restarts with exponential backoff capped at 30s.
- Every worker restart logged at WARN with worker name, error, attempt count, and delay.

---

## 10. Dependency injection (main.ts)

```typescript
// src/main.ts — wiring only
const sql = postgres(config.DATABASE_URL)
const stockRepo = new StockRepo(sql)
const orderRepo = new OrderRepo(sql)
const hub = new Hub()
const executor = buildExecutor(config, orderRepo)
const stockService = new StockService(stockRepo)
const orderService = new OrderService(orderRepo, executor, subManager)
const deps: AppDeps = { stockService, orderService, hub, ... }

const app = buildServer(deps)
const supervisor = new Supervisor()
supervisor.add(new FeedWorker(config, hub, candleBuilder))
supervisor.add(new OrderWorker(config, orderRepo, positionRepo))

const controller = new AbortController()
process.on("SIGTERM", () => controller.abort())
process.on("SIGINT", () => controller.abort())

await Promise.all([
  app.listen({ port: Number(config.PORT) }),
  supervisor.start(controller.signal),
])
```

Rules:
- `main.ts` wires everything — no business logic.
- Graceful shutdown via `AbortController` — `SIGTERM` and `SIGINT` both call `controller.abort()`.
- All `new` calls for services, repos, workers in `main.ts` only — never inside other classes.
- `sql` (postgres.js) created once and passed to all repos that need it.

---

## Done criteria

- [ ] No `process.env` outside `src/config/config.ts`.
- [ ] Config validated with Zod at startup — startup crashes on missing required vars.
- [ ] `buildServer` is a factory — not a module-level Fastify singleton.
- [ ] All routes have `schema: { response: { 200: ... } }` — no untyped responses.
- [ ] Handlers are thin: parse → service → `return reply.send(result)`. No business logic.
- [ ] Services catch repo/external errors, log with structured fields, throw `AppError`.
- [ ] Repositories use postgres.js tagged templates exclusively — no string concatenation.
- [ ] No empty `catch` blocks — every catch logs, throws AppError, or re-throws.
- [ ] Logging uses pino with structured fields — no `console.log`.
- [ ] Logging never includes tokens, passwords, or PII.
- [ ] Workers receive AbortSignal — no `process.exit()` inside workers.
- [ ] Hub cleans up closed clients on `close` event.
- [ ] `bun run typecheck` passes with zero errors.
- [ ] `bun test` passes.
