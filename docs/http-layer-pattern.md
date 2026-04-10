# HTTP Layer Pattern

Implementation reference for the centralized fetch architecture.
Rules are in `rules/http-layer-rules.md`. This file contains the code shapes.

---

## File structure

```
src/
  lib/
    http/
      client.ts      — only file that calls fetch()
      errors.ts      — ApiError type, error mapping, message extraction
      index.ts       — public re-exports
    env.ts           — VITE_API_URL and other env vars (already required by ui-rules)
  features/
    <feature>/
      api/
        <feature>Api.ts   — typed feature calls
        schemas.ts         — zod schemas or type guards
```

---

## errors.ts

```typescript
export type ApiError = {
  status: number
  message: string
  details?: unknown
}

// User-facing messages by status code
const STATUS_MESSAGES: Record<number, string> = {
  400: 'Bad request.',
  401: 'You are not logged in.',
  403: 'You do not have permission to do this.',
  404: 'Not found.',
  409: 'Conflict — this already exists.',
  422: 'Validation error.',
  429: 'Too many requests. Please wait.',
  500: 'Server error. Please try again.',
  503: 'Service unavailable.',
}

export function isAbortError(err: unknown): boolean {
  return err instanceof DOMException && err.name === 'AbortError'
}

export function extractBackendMessage(body: unknown): string | undefined {
  if (typeof body === 'object' && body !== null) {
    const b = body as Record<string, unknown>
    if (typeof b.message === 'string') return b.message
    if (typeof b.detail === 'string') return b.detail
    if (typeof b.error === 'string') return b.error
  }
  return undefined
}

export function toApiError(status: number, body: unknown): ApiError {
  return {
    status,
    message: extractBackendMessage(body) ?? STATUS_MESSAGES[status] ?? 'An unexpected error occurred.',
    details: body,
  }
}
```

---

## client.ts

```typescript
import { env } from '@/lib/env'
import { ApiError, isAbortError, toApiError } from './errors'

export type ApiResult<T> =
  | { ok: true;  data: T }
  | { ok: false; error: ApiError }

const DEFAULT_TIMEOUT_MS = 15_000

type RequestOptions = {
  method?: string
  headers?: Record<string, string>
  body?: unknown
  signal?: AbortSignal
  timeoutMs?: number
}

function buildURL(path: string): string {
  if (path.startsWith('http://') || path.startsWith('https://')) return path
  const base = env.VITE_API_URL.replace(/\/$/, '')
  return `${base}${path}`
}

function normalizeBody(body: unknown): { body: BodyInit | undefined; contentType: string | undefined } {
  if (body === undefined || body === null) return { body: undefined, contentType: undefined }
  if (
    body instanceof FormData ||
    body instanceof Blob ||
    body instanceof URLSearchParams ||
    body instanceof ReadableStream ||
    typeof body === 'string'
  ) {
    return { body, contentType: undefined }   // caller controls Content-Type
  }
  return { body: JSON.stringify(body), contentType: 'application/json' }
}

export async function request<T>(
  path: string,
  options: RequestOptions = {}
): Promise<ApiResult<T>> {
  const { method = 'GET', headers = {}, body, signal, timeoutMs = DEFAULT_TIMEOUT_MS } = options

  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), timeoutMs)
  signal?.addEventListener('abort', () => controller.abort())

  const { body: normalizedBody, contentType } = normalizeBody(body)

  const finalHeaders: Record<string, string> = { ...headers }
  if (contentType) finalHeaders['Content-Type'] = contentType

  try {
    const res = await fetch(buildURL(path), {
      method,
      headers: finalHeaders,
      body: normalizedBody,
      signal: controller.signal,
    })

    clearTimeout(timer)

    // 204 No Content — valid success with no body
    if (res.status === 204) return { ok: true, data: undefined as T }

    let parsed: unknown
    const text = await res.text()
    try {
      parsed = text.length ? JSON.parse(text) : undefined
    } catch {
      parsed = text   // non-JSON response — pass raw text
    }

    if (!res.ok) {
      return { ok: false, error: toApiError(res.status, parsed) }
    }

    return { ok: true, data: parsed as T }

  } catch (err) {
    clearTimeout(timer)
    if (isAbortError(err)) {
      return { ok: false, error: { status: 0, message: 'Request cancelled.', details: err } }
    }
    return { ok: false, error: { status: 0, message: 'Network error. Check your connection.', details: err } }
  }
}

// --- Streaming (SSE / chunked text) ---

type StreamResult = {
  chunks: AsyncIterable<string>
  cancel: () => void
}

export async function requestStream(
  path: string,
  options: Omit<RequestOptions, 'timeoutMs'> & { idleTimeoutMs?: number } = {}
): Promise<ApiResult<StreamResult>> {
  const { method = 'GET', headers = {}, body, signal } = options

  const controller = new AbortController()
  signal?.addEventListener('abort', () => controller.abort())

  const { body: normalizedBody, contentType } = normalizeBody(body)
  const finalHeaders: Record<string, string> = { ...headers }
  if (contentType) finalHeaders['Content-Type'] = contentType

  try {
    const res = await fetch(buildURL(path), {
      method,
      headers: finalHeaders,
      body: normalizedBody,
      signal: controller.signal,
    })

    if (!res.ok || !res.body) {
      let parsed: unknown
      try { parsed = await res.json() } catch { parsed = undefined }
      return { ok: false, error: toApiError(res.status, parsed) }
    }

    const reader = res.body.getReader()
    const decoder = new TextDecoder()

    async function* iterate(): AsyncIterable<string> {
      try {
        while (true) {
          const { done, value } = await reader.read()
          if (done) break
          yield decoder.decode(value, { stream: true })
        }
      } finally {
        reader.releaseLock()
      }
    }

    return {
      ok: true,
      data: {
        chunks: iterate(),
        cancel: () => controller.abort(),
      },
    }
  } catch (err) {
    if (isAbortError(err)) {
      return { ok: false, error: { status: 0, message: 'Stream cancelled.', details: err } }
    }
    return { ok: false, error: { status: 0, message: 'Network error.', details: err } }
  }
}
```

---

## index.ts

```typescript
export { request, requestStream } from './client'
export type { ApiResult } from './client'
export type { ApiError } from './errors'
```

---

## Feature API module — `src/features/users/api/usersApi.ts`

```typescript
import { request } from '@/lib/http'
import type { ApiResult } from '@/lib/http'
import { validateUser, validateUserList } from './schemas'
import type { User } from '../types'

export async function getUser(id: string, signal?: AbortSignal): Promise<ApiResult<User>> {
  const result = await request<unknown>(`/api/v1/users/${id}`, { signal })
  if (!result.ok) return result

  const user = validateUser(result.data)   // validates shape
  if (!user) return { ok: false, error: { status: 422, message: 'Unexpected response format from server.' } }

  return { ok: true, data: user }
}

export async function listUsers(signal?: AbortSignal): Promise<ApiResult<User[]>> {
  const result = await request<unknown>('/api/v1/users', { signal })
  if (!result.ok) return result

  const users = validateUserList(result.data)
  if (!users) return { ok: false, error: { status: 422, message: 'Unexpected response format from server.' } }

  return { ok: true, data: users }
}

export async function createUser(
  body: { name: string; email: string },
  signal?: AbortSignal
): Promise<ApiResult<User>> {
  const result = await request<unknown>('/api/v1/users', { method: 'POST', body, signal })
  if (!result.ok) return result

  const user = validateUser(result.data)
  if (!user) return { ok: false, error: { status: 422, message: 'Unexpected response format from server.' } }

  return { ok: true, data: user }
}
```

---

## schemas.ts — with zod (preferred if installed)

```typescript
import { z } from 'zod'
import type { User } from '../types'

const UserSchema = z.object({
  id: z.string(),
  name: z.string(),
  email: z.string().email(),
  createdAt: z.string(),
})

const UserListSchema = z.array(UserSchema)

export function validateUser(data: unknown): User | null {
  const result = UserSchema.safeParse(data)
  return result.success ? result.data : null
}

export function validateUserList(data: unknown): User[] | null {
  const result = UserListSchema.safeParse(data)
  return result.success ? result.data : null
}
```

## schemas.ts — without zod (type guards)

```typescript
import type { User } from '../types'

function isUser(data: unknown): data is User {
  return (
    typeof data === 'object' &&
    data !== null &&
    typeof (data as Record<string, unknown>).id === 'string' &&
    typeof (data as Record<string, unknown>).name === 'string' &&
    typeof (data as Record<string, unknown>).email === 'string'
  )
}

export function validateUser(data: unknown): User | null {
  return isUser(data) ? data : null
}

export function validateUserList(data: unknown): User[] | null {
  return Array.isArray(data) && data.every(isUser) ? data : null
}
```

---

## Hook consuming validated API result

```typescript
// features/users/hooks/useUser.ts
import { useQuery } from '@tanstack/react-query'
import { getUser } from '../api/usersApi'

export function useUser(id: string) {
  return useQuery({
    queryKey: ['user', id],
    queryFn: ({ signal }) => getUser(id, signal).then(result => {
      if (!result.ok) throw new Error(result.error.message)  // React Query handles error state
      return result.data
    }),
  })
}
```

---

## Zustand store — normalized state shape

```typescript
// features/chat/stores/chat.store.ts — domain/server-backed state
type ChatState = {
  // normalized collections — keyed by id, not nested arrays
  chats: Record<string, Chat>
  messagesByChatId: Record<string, Message[]>
  messagesLoadedByChatId: Record<string, boolean>
  latestUserMessageIdByChatId: Record<string, string>

  // durable control flags
  isStreaming: boolean
  activeStreamChatId: string | null
  streamCancel: (() => void) | null
  lastError: string | null

  // actions
  hydrateChats: () => Promise<void>
  loadMessagesIfNeeded: (chatId: string) => Promise<void>
  sendMessage: (chatId: string, content: string) => Promise<void>
  renameChat: (chatId: string, newName: string) => Promise<void>
  deleteChat: (chatId: string) => Promise<void>
  cancelCurrentStream: () => void
}

// features/chat/stores/ui.store.ts — pure UI/session state (separate store)
type ChatUIState = {
  sidebarOpen: boolean
  activeChatId: string | null
  composerDraft: string
  setSidebarOpen: (open: boolean) => void
  setActiveChatId: (id: string | null) => void
  setComposerDraft: (text: string) => void
}
```

---

## Zustand store — pure helper functions

```typescript
// Outside the store body — pure, testable, no side effects

function replaceChatMessages(
  state: ChatState,
  chatId: string,
  messages: Message[]
): Partial<ChatState> {
  return { messagesByChatId: { ...state.messagesByChatId, [chatId]: messages } }
}

function appendChunk(
  messagesByChatId: Record<string, Message[]>,
  chatId: string,
  messageId: string,
  chunk: string
): Record<string, Message[]> {
  const messages = messagesByChatId[chatId] ?? []
  return {
    ...messagesByChatId,
    [chatId]: messages.map(m =>
      m.id === messageId ? { ...m, content: m.content + chunk } : m
    ),
  }
}

function touchChat(chats: Record<string, Chat>, chatId: string): Record<string, Chat> {
  const chat = chats[chatId]
  if (!chat) return chats
  return { ...chats, [chatId]: { ...chat, updatedAt: new Date().toISOString() } }
}

function buildStreamFailureState(chatId: string, error: string): Partial<ChatState> {
  return {
    isStreaming: false,
    activeStreamChatId: null,
    streamCancel: null,
    lastError: error,
  }
}
```

---

## Zustand store — standard action pattern

```typescript
// features/users/stores/usersStore.ts
import { create } from 'zustand'
import { getUser, listUsers, createUser } from '../api/usersApi'
import type { User } from '../types'

type UsersState = {
  user: User | null
  users: User[]
  loading: boolean
  error: string | null
  fetchUser: (id: string) => Promise<void>
  fetchUsers: () => Promise<void>
  createUser: (body: { name: string; email: string }) => Promise<void>
  clearError: () => void
}

export const useUsersStore = create<UsersState>((set) => ({
  user: null,
  users: [],
  loading: false,
  error: null,

  fetchUser: async (id) => {
    set({ loading: true, error: null })
    const result = await getUser(id)
    if (!result.ok) { set({ loading: false, error: result.error.message }); return }
    set({ loading: false, user: result.data })  // result.data is already validated
  },

  fetchUsers: async () => {
    set({ loading: true, error: null })
    const result = await listUsers()
    if (!result.ok) { set({ loading: false, error: result.error.message }); return }
    set({ loading: false, users: result.data })
  },

  createUser: async (body) => {
    set({ loading: true, error: null })
    const result = await createUser(body)
    if (!result.ok) { set({ loading: false, error: result.error.message }); return }
    set((state) => ({ loading: false, users: [...state.users, result.data] }))
  },

  clearError: () => set({ error: null }),
}))
```

---

## Zustand store — streaming action pattern

```typescript
// features/chat/stores/chatStore.ts
import { create } from 'zustand'
import { streamCompletion } from '../api/chatApi'

type ChatState = {
  messages: Array<{ role: 'user' | 'assistant'; content: string }>
  streaming: boolean
  streamBuffer: string
  error: string | null
  cancelStream: (() => void) | null
  sendMessage: (content: string) => Promise<void>
  cancelCurrentStream: () => void
}

export const useChatStore = create<ChatState>((set, get) => ({
  messages: [],
  streaming: false,
  streamBuffer: '',
  error: null,
  cancelStream: null,

  sendMessage: async (content) => {
    const userMessage = { role: 'user' as const, content }
    set((state) => ({
      messages: [...state.messages, userMessage],
      streaming: true,
      streamBuffer: '',
      error: null,
    }))

    // Transport/parsing stays in API layer — store only receives { chunks, cancel }
    const result = await streamCompletion(content)
    if (!result.ok) {
      set({ streaming: false, error: result.error.message })
      return
    }

    const { chunks, cancel } = result.data
    set({ cancelStream: cancel })

    try {
      for await (const chunk of chunks) {
        set((state) => ({ streamBuffer: state.streamBuffer + chunk }))
      }
      // Commit completed stream as assistant message
      set((state) => ({
        messages: [...state.messages, { role: 'assistant', content: state.streamBuffer }],
        streaming: false,
        streamBuffer: '',
        cancelStream: null,
      }))
    } catch {
      set({ streaming: false, streamBuffer: '', cancelStream: null })
    }
  },

  cancelCurrentStream: () => {
    get().cancelStream?.()
    set({ streaming: false, streamBuffer: '', cancelStream: null })
  },
}))
```

---

## Narrow selectors in components

```typescript
// AppShell.tsx — layout component, reads only sidebar flag
const sidebarOpen = useChatUIStore((s) => s.sidebarOpen)
const setSidebarOpen = useChatUIStore((s) => s.setSidebarOpen)

// ChatWindow.tsx — reads messages for one chat only
const messages = useChatStore((s) => s.messagesByChatId[chatId] ?? [])
const isStreaming = useChatStore((s) => s.isStreaming && s.activeStreamChatId === chatId)

// PromptBox.tsx — reads only what it needs to send
const sendMessage = useChatStore((s) => s.sendMessage)   // stable ref — no re-render on data change
const isStreaming = useChatStore((s) => s.isStreaming)
const draft = useChatUIStore((s) => s.composerDraft)

// ChatList.tsx — reads collection, nothing else
const chats = useChatStore((s) => s.chats)
const activeChatId = useChatUIStore((s) => s.activeChatId)
```

---

## Optimistic update pattern

```typescript
updateItem: async (id, patch) => {
  // 1. snapshot for rollback
  const prev = get().items

  // 2. optimistic update
  set((state) => ({
    items: state.items.map(i => i.id === id ? { ...i, ...patch } : i)
  }))

  // 3. call API
  const result = await updateItem(id, patch)

  // 4. rollback on failure
  if (!result.ok) {
    set({ items: prev, error: result.error.message })
    return
  }

  // 5. confirm with validated server data
  set((state) => ({
    items: state.items.map(i => i.id === id ? result.data : i)
  }))
},
```

---

## Migration checklist

When adding this to an existing project:

- [ ] Inspect repo — note existing fetch call sites and any existing HTTP helpers
- [ ] Create `src/lib/http/errors.ts`
- [ ] Create `src/lib/http/client.ts`
- [ ] Create `src/lib/http/index.ts`
- [ ] Check if zod is installed — choose schemas.ts strategy accordingly
- [ ] For each feature with existing API calls:
  - [ ] Create `src/features/<feature>/api/<feature>Api.ts`
  - [ ] Create `src/features/<feature>/api/schemas.ts`
  - [ ] Migrate existing fetch calls into the feature API module
  - [ ] Remove duplicated error/request logic
- [ ] Verify: zero `fetch()` calls outside `client.ts`
- [ ] Run `tsc --noEmit` — fix all type errors from result shape changes
- [ ] Run tests — verify behaviour unchanged
