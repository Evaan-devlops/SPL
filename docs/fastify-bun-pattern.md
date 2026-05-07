# Fastify + Bun Pattern

Stack: Bun · Fastify · postgres.js · Zod · pino

## Folder structure

```
ts-backend/
  src/
    config/
      config.ts           # all env loading — only place for process.env
    db/
      pool.ts             # postgres.js SQL client, exported as sql
      migrations.ts       # apply migrations/001_*.sql in order at startup
    migrations/
      001_core_tables.sql
      002_candles_positions.sql
    domain/               # pure TypeScript types — no I/O, no DB
      types.ts
    api/
      server.ts           # Fastify app factory (not a singleton)
      middleware/
        request-id.ts
        access-log.ts
        error-handler.ts
        auth.ts
      handlers/
        stocks.ts         # thin: parse → call service → reply
        profile.ts
        ltp.ts
        order.ts
        status.ts
        ws.ts
        health.ts
      schemas/            # Zod schemas per handler
        stocks.schema.ts
        order.schema.ts
    services/             # business logic, orchestration, external calls
    repositories/         # postgres.js queries — never in services directly
    hub/                  # WebSocket fan-out
    workers/              # supervised background workers
  tests/
  .env.example
  bunfig.toml
  package.json
  tsconfig.json
```

## Rules

- All `process.env` access in `src/config/config.ts` only — never elsewhere.
- Route handlers do only: parse input → call service → reply. No business logic.
- All responses typed via Zod schemas passed to Fastify `schema:` option.
- Business logic in `services/`, DB queries in `repositories/` — services never query DB directly.
- Provider/integration errors caught in services, converted to typed AppError.
- No raw Error messages or stack traces in API responses.
- pino only — no `console.log` anywhere.
- WebSocket payloads use explicit typed event shapes — never ad hoc objects.

---

## Config pattern (config.ts)

```typescript
// src/config/config.ts
import { z } from "zod"

const ConfigSchema = z.object({
  PORT: z.string().default("8080"),
  ENV: z.enum(["development", "production"]).default("development"),
  DATABASE_URL: z.string().min(1),
  DHAN_TOKEN: z.string().min(1),
  DHAN_CLIENT_ID: z.string().min(1),
  DHAN_BASE_URL: z.string().default("https://api.dhan.co/v2"),
  DHAN_FEED_URL: z.string().default("wss://api-feed.dhan.co"),
  DHAN_ORDER_URL: z.string().default("wss://api-order-update.dhan.co"),
  JWT_SECRET: z.string().min(1),
  EXECUTION_MODE: z.enum(["paper", "live"]).default("paper"),
  CANDLE_RETENTION_DAYS: z.coerce.number().default(30),
  RAW_TICK_RETENTION_HOURS: z.coerce.number().default(0),
})

function loadConfig() {
  const result = ConfigSchema.safeParse(process.env)
  if (!result.success) {
    const missing = result.error.issues.map(i => i.path.join(".")).join(", ")
    throw new Error(`Missing required config: ${missing}`)
  }
  return result.data
}

export type Config = z.infer<typeof ConfigSchema>
export const config = loadConfig()  // fail fast at startup
```

---

## Fastify server factory (server.ts)

```typescript
// src/api/server.ts
import Fastify from "fastify"
import { config } from "../config/config.js"
import { addRequestId } from "./middleware/request-id.js"
import { addAccessLog } from "./middleware/access-log.js"
import { addErrorHandler } from "./middleware/error-handler.js"
import { registerRoutes } from "./routes.js"
import type { AppDeps } from "../types.js"

export function buildServer(deps: AppDeps) {
  const app = Fastify({
    logger: false,  // pino managed separately
    disableRequestLogging: true,
  })

  addRequestId(app)
  addAccessLog(app)
  addErrorHandler(app)
  registerRoutes(app, deps)

  return app
}
```

Rules:
- `buildServer` is a factory function — not a module-level singleton.
- All dependencies injected via `deps` — no imports of singletons inside handlers.
- Middleware registered in order: request-id → access-log → error-handler.

---

## AppError — domain exception

```typescript
// src/domain/types.ts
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

Services throw `AppError`. The global error handler in `error-handler.ts` converts it to JSON. Never throw raw `Error` from services for expected failures.

---

## Error handler

```typescript
// src/api/middleware/error-handler.ts
import type { FastifyInstance } from "fastify"
import { AppError } from "../../domain/types.js"
import { logger } from "../../config/logger.js"

export function addErrorHandler(app: FastifyInstance): void {
  app.setErrorHandler((err, req, reply) => {
    if (err instanceof AppError) {
      return reply.status(err.statusCode).send({ error: err.message, code: err.code })
    }
    if (err.validation) {
      return reply.status(400).send({ error: err.message })
    }
    logger.error({ err, reqId: req.id }, "unhandled error")
    const message = config.ENV === "development" ? err.message : "An unexpected error occurred."
    return reply.status(500).send({ error: message })
  })
}
```

Standard error shape: `{ "error": string, "code"?: string }`

---

## Thin handler

```typescript
// src/api/handlers/stocks.ts
import type { FastifyInstance } from "fastify"
import { StockSearchQuerySchema } from "../schemas/stocks.schema.js"
import type { StockService } from "../../services/stock.service.js"

export function registerStocksRoutes(app: FastifyInstance, service: StockService): void {
  app.get("/api/stocks/search", {
    schema: {
      querystring: StockSearchQuerySchema,
      response: { 200: StocksResponseSchema },
    },
  }, async (req, reply) => {
    const { q, limit } = req.query as { q: string; limit: number }
    const stocks = await service.search(q, limit)
    return reply.send(stocks)
  })
}
```

Rules:
- Handlers receive injected services — never import services directly.
- Fastify `schema:` validates input and serializes output — Zod enforces at build time, Fastify at runtime.
- No `try/catch` in handlers — `setErrorHandler` handles all errors.
- `return reply.send(...)` — never `reply.send()` without return.

---

## Zod schemas

```typescript
// src/api/schemas/stocks.schema.ts
import { z } from "zod"

export const StockSearchQuerySchema = z.object({
  q: z.string().min(1).max(50),
  limit: z.coerce.number().int().min(1).max(50).default(10),
})

export const StockItemSchema = z.object({
  securityId: z.number(),
  tradingSymbol: z.string(),
  exchange: z.string(),
  instrumentName: z.string(),
  fullName: z.string(),
})

export const StocksResponseSchema = z.array(StockItemSchema)
```

Rules:
- One schema file per handler group.
- Schemas define both request validation (querystring/body) and response serialization.
- Shared domain types extracted to `domain/types.ts` — not duplicated across schemas.
- Use `z.coerce` for query params (always strings from HTTP).

---

## Service

```typescript
// src/services/stock.service.ts
import type { StockRepo } from "../repositories/stock.repo.js"
import type { Stock } from "../domain/types.js"
import { AppError } from "../domain/types.js"
import { logger } from "../config/logger.js"

export class StockService {
  constructor(private readonly repo: StockRepo) {}

  async search(query: string, limit: number): Promise<Stock[]> {
    try {
      return await this.repo.search(query, limit)
    } catch (err) {
      logger.error({ err, query }, "stock search failed")
      throw new AppError(502, "Search unavailable. Please try again.")
    }
  }
}
```

Rules:
- Services catch low-level errors from repos/external calls, log with context, throw AppError.
- Never let raw DB errors or SDK errors bubble to handlers.
- Constructor receives dependencies — no `new` calls inside service methods.
- A service must never call another service — shared logic goes in `src/lib/`.

---

## Repository (postgres.js)

```typescript
// src/repositories/stock.repo.ts
import type { Sql } from "postgres"
import type { Stock } from "../domain/types.js"

export class StockRepo {
  constructor(private readonly sql: Sql) {}

  async search(query: string, limit: number): Promise<Stock[]> {
    const rows = await this.sql<Stock[]>`
      SELECT
        security_id  AS "securityId",
        trading_symbol AS "tradingSymbol",
        exchange,
        instrument_name AS "instrumentName",
        full_name AS "fullName"
      FROM stock_list
      WHERE
        to_tsvector('simple', trading_symbol || ' ' || full_name) @@ plainto_tsquery('simple', ${query})
        OR trading_symbol ILIKE ${'%' + query + '%'}
      ORDER BY trading_symbol
      LIMIT ${limit}
    `
    return rows
  }
}
```

Rules:
- All queries use postgres.js tagged template literals — never string concatenation.
- Column aliases in SQL use camelCase AS to match domain types.
- No business logic in repositories.
- Repositories take `sql: Sql` in constructor — never create their own connection.

---

## postgres.js pool (db/pool.ts)

```typescript
// src/db/pool.ts
import postgres from "postgres"
import { config } from "../config/config.js"

export const sql = postgres(config.DATABASE_URL, {
  max: 20,
  idle_timeout: 30,
  connect_timeout: 10,
  transform: postgres.camel,
})
```

---

## pino logger (config/logger.ts)

```typescript
// src/config/logger.ts
import pino from "pino"
import { config } from "./config.js"

export const logger = pino({
  level: config.ENV === "production" ? "info" : "debug",
  ...(config.ENV !== "production" && {
    transport: { target: "pino-pretty", options: { colorize: true } },
  }),
})
```

Rules:
- One logger instance, imported everywhere.
- Structured fields: `{ err, reqId, userId, securityId }` — never interpolated strings.
- Never log tokens, passwords, or PII.

---

## Done criteria

- [ ] All `process.env` access is only in `src/config/config.ts`.
- [ ] Config validated with Zod at startup — missing required vars crash immediately.
- [ ] `buildServer` is a factory — no module-level Fastify singletons.
- [ ] All routes have Fastify `schema:` with response type — no untyped replies.
- [ ] Handlers are thin: parse → service → reply. No business logic.
- [ ] Services catch repo/external errors, log, throw AppError — no raw errors to handlers.
- [ ] Repositories use postgres.js tagged templates — no string concatenation.
- [ ] pino only — no `console.log` anywhere.
- [ ] `bun run typecheck` (tsc --noEmit) passes.
- [ ] `bun test` passes.
