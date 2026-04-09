import { ChatPanel } from "../features/chat/ChatPanel";
import { env } from "../lib/env";

export function App() {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <main className="mx-auto max-w-3xl p-6">
        <header className="mb-6">
          <h1 className="text-2xl font-bold">{env.appName}</h1>
          <p className="text-sm text-slate-600">
            React + FastAPI starter for AI, RAG, and agent-based apps.
          </p>
        </header>
        <ChatPanel />
      </main>
    </div>
  );
}
