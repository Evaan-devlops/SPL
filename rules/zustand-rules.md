# Zustand Rules

Applies to every React + TypeScript + Zustand frontend built with SPL.
Works in conjunction with `rules/http-layer-rules.md`.
Implementation reference: `docs/http-layer-pattern.md`.

---

## The 4-layer architecture

This is the only acceptable data flow:

```
HTTP client layer   →  request wrapper only (client.ts)
Feature API layer   →  validated endpoint functions only (featureApi.ts + schemas.ts)
Zustand layer       →  state + business actions only (feature.store.ts + ui.store.ts)
Component layer     →  narrow selectors + rendering only
```

No layer may reach past the one directly above it.

---

## 1. Split stores by concern

**Two stores per feature domain — never one giant global store:**

| Store | File | Owns |
|-------|------|------|
| Domain store | `chat.store.ts` | Server-backed data, async business actions, derived state |
| UI store | `ui.store.ts` | Session state, layout flags, ephemeral UI state |

```typescript
// chat.store.ts — server-backed domain state
// chats, messages, streaming state, send/rename/delete actions

// ui.store.ts — pure UI/session state
// sidebarOpen, activeTab, selectedTheme, toastQueue
```

Never mix server-backed state with pure UI state in one store.
Never create one global store with everything in it.

---

## 2. What Zustand stores own

- Server-backed domain data (chats, messages, users)
- Durable control flags (`isStreaming`, `activeStreamChatId`, `streamCancel`, `lastError`)
- Async business actions that directly mutate store state (`hydrateChats`, `sendMessage`, `renameChat`, `deleteChat`)
- Optimistic pending state
- Stream state machine state
- UI session state (in `ui.store.ts` only)

---

## 3. What Zustand stores must NOT own

- `fetch()` calls — belongs in `src/lib/http/client.ts`
- JSON parsing or response body reading
- Response shape validation — belongs in `schemas.ts`
- Status-to-message mapping — belongs in `errors.ts`
- Repeated `if (!result.ok || !result.data)` shape checks
- `"unexpected format"` branches
- Custom streaming transport — belongs in `requestStream()`

Violation: any of the above in a store is a blocker.

---

## 4. Normalized state for collections

Use normalized (keyed by id) state for all collections. Never deeply nested arrays.

```typescript
// BAD — nested arrays, hard to update, slow lookups
type BadState = {
  chats: Array<{ id: string; messages: Message[] }>
}

// GOOD — normalized, O(1) lookup, easy targeted updates
type GoodState = {
  chats: Record<string, Chat>
  messagesByChatId: Record<string, Message[]>
  messagesLoadedByChatId: Record<string, boolean>
  latestUserMessageIdByChatId: Record<string, string>
}
```

Benefits: targeted updates without re-rendering unrelated components, cheap existence checks, easy merging of optimistic and confirmed state.

---

## 5. Pure helper functions outside the store body

Extract pure state-transform helpers outside the store definition.
This keeps actions readable, keeps the store body small, and makes helpers independently testable.

```typescript
// Outside store — pure functions, no side effects
function replaceChatMessages(
  state: ChatState,
  chatId: string,
  messages: Message[]
): Partial<ChatState> {
  return { messagesByChatId: { ...state.messagesByChatId, [chatId]: messages } }
}

function buildStreamFailureState(chatId: string, error: string): Partial<ChatState> {
  return { isStreaming: false, activeStreamChatId: null, streamCancel: null, lastError: error }
}

function touchChat(chats: Record<string, Chat>, chatId: string): Record<string, Chat> {
  const chat = chats[chatId]
  if (!chat) return chats
  return { ...chats, [chatId]: { ...chat, updatedAt: new Date().toISOString() } }
}

// Inside store — actions stay readable because complexity is in helpers
sendMessage: async (chatId, content) => {
  // ...
  set(replaceChatMessages(get(), chatId, confirmedMessages))
  set((s) => ({ chats: touchChat(s.chats, chatId) }))
}
```

---

## 6. Defensive early returns in actions

Every async action must guard against invalid states before doing work.

```typescript
sendMessage: async (chatId, content) => {
  if (get().isStreaming) return              // already streaming — ignore
  if (!content.trim()) return               // empty message — ignore
  if (!get().chats[chatId]) return          // chat doesn't exist — ignore
  // proceed
},

loadMessagesIfNeeded: async (chatId) => {
  if (get().messagesLoadedByChatId[chatId]) return  // already loaded — skip re-fetch
  // proceed
},

renameChat: async (chatId, newName) => {
  if (!newName.trim()) return               // empty name — ignore
  // proceed
},
```

---

## 7. Store action pattern

Every async action follows this exact flow:

```
1. defensive early returns (guard invalid states)
2. set loading = true, error = null
3. call feature API function — never fetch directly
4. if !result.ok  → set loading = false, error = result.error.message, return
5. if result.ok   → set loading = false, update normalized state from result.data
```

`result.data` is already validated before it reaches the store. The store trusts it — no shape checks.

---

## 8. Streaming as a state machine

Streaming is a long-running flow — model it as an explicit state machine, not "just another request."

```
States:  idle → pending → streaming → done
                                    ↘ error
                                    ↘ cancelled
```

```typescript
// Store state for streaming
type StreamState = {
  isStreaming: boolean
  activeStreamChatId: string | null
  streamCancel: (() => void) | null
  lastError: string | null
}
```

Transitions:
- `idle → pending`: action called, optimistic message inserted
- `pending → streaming`: API returns `{ ok: true, data: { chunks, cancel } }`
- `streaming → done`: async iterator exhausted, confirmed messages replace optimistic
- `streaming → error`: API returns `{ ok: false }` or network fails
- `streaming → cancelled`: `cancelStream()` called by user

The store never builds its own `EventSource`, `ReadableStream`, or abort logic. It uses `cancel()` from the API result.

---

## 9. Optimistic updates with server reconciliation

```typescript
sendMessage: async (chatId, content) => {
  // 1. insert optimistic pending messages immediately
  const tempUserId = `temp-user-${Date.now()}`
  const tempAssistantId = `temp-asst-${Date.now()}`
  set((s) => ({
    messagesByChatId: {
      ...s.messagesByChatId,
      [chatId]: [
        ...(s.messagesByChatId[chatId] ?? []),
        { id: tempUserId, role: 'user', content, pending: true },
        { id: tempAssistantId, role: 'assistant', content: '', pending: true },
      ],
    },
    isStreaming: true,
  }))

  // 2. start stream
  const result = await chatApi.streamMessage(chatId, content)
  if (!result.ok) {
    // remove optimistic messages, set error
    set(buildStreamFailureState(chatId, result.error.message))
    return
  }

  // 3. on stream start, replace temp messages with real server-confirmed messages
  //    (server returns the real message IDs immediately on stream open)
  const { chunks, cancel, userMessageId, assistantMessageId } = result.data
  set((s) => ({
    streamCancel: cancel,
    latestUserMessageIdByChatId: { ...s.latestUserMessageIdByChatId, [chatId]: userMessageId },
    // replace temp IDs with confirmed server IDs
    messagesByChatId: reconcileOptimistic(s.messagesByChatId[chatId], tempUserId, userMessageId, tempAssistantId, assistantMessageId),
  }))

  // 4. stream chunks into assistant message
  for await (const chunk of chunks) {
    set((s) => ({ messagesByChatId: appendChunk(s.messagesByChatId, chatId, assistantMessageId, chunk) }))
  }

  set({ isStreaming: false, streamCancel: null })
}
```

---

## 10. Narrow selectors in components

Components subscribe only to the slice they render. Never subscribe to the whole store.

```typescript
// BAD — re-renders on any store change
const store = useChatStore()
const chats = store.chats

// GOOD — re-renders only when chats changes
const chats = useChatStore((s) => s.chats)
const isStreaming = useChatStore((s) => s.isStreaming)
const sendMessage = useChatStore((s) => s.sendMessage)  // stable reference — won't re-render
```

Selector rule per component type:
- List components: select the collection only (`s.chats`)
- Item components: select by id (`s.messagesByChatId[chatId]`)
- Status components: select flags only (`s.isStreaming`, `s.lastError`)
- Action-only components: select action functions only — no state selected

---

## 11. Async actions belong in the store, not in components

Business logic that mutates store state belongs in the store — not in `useEffect`, not in event handlers in components.

```typescript
// BAD — async logic in component
function ChatWindow() {
  const { chats, setChats } = useChatStore()
  useEffect(() => {
    chatApi.listChats().then(result => {
      if (result.ok) setChats(result.data)
    })
  }, [])
}

// GOOD — component calls store action
function ChatWindow() {
  const hydrateChats = useChatStore((s) => s.hydrateChats)
  useEffect(() => { hydrateChats() }, [hydrateChats])
}
```

Exception: actions that do not mutate store state (navigation, clipboard, analytics) may stay in components.

---

## 12. Error display contract

Stores surface errors as `error: string | null` only. Components read and display — no mapping.

```typescript
// In store
set({ error: result.error.message })   // already user-safe from errors.ts

// In component
const error = useChatStore((s) => s.lastError)
if (error) return <ErrorMessage message={error} />
```

---

## 13. Done criteria

- [ ] Domain state in `feature.store.ts`, UI state in `ui.store.ts` — not mixed
- [ ] Collections normalized by id — no deeply nested arrays
- [ ] Pure helper functions extracted outside store body
- [ ] All async actions have defensive early returns
- [ ] Streaming modeled as state machine with explicit states
- [ ] Optimistic state reconciled with server-confirmed state on stream open
- [ ] Components use narrow selectors — no whole-store subscriptions
- [ ] Async business logic in store actions — not in `useEffect` in components
- [ ] No `fetch()`, parsing, or shape validation in any store
- [ ] `tsc --noEmit` passes
