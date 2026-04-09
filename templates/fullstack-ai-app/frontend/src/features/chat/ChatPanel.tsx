import { FormEvent, useState } from "react";
import { StateMessage } from "../../components/StateMessage";
import { useChat } from "../../hooks/useChat";

export function ChatPanel() {
  const [prompt, setPrompt] = useState("");
  const { answer, loading, error, sendPrompt } = useChat();

  const onSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!prompt.trim()) return;
    await sendPrompt(prompt.trim());
  };

  return (
    <section className="space-y-4">
      <form onSubmit={onSubmit} className="rounded-lg border border-slate-200 bg-white p-4">
        <label htmlFor="prompt" className="mb-2 block text-sm font-medium">
          Ask something
        </label>
        <textarea
          id="prompt"
          className="h-28 w-full rounded-md border border-slate-300 p-2 text-sm outline-none ring-brand-500 focus:ring-2"
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          placeholder="Explain how this template is structured..."
        />
        <button
          type="submit"
          className="mt-3 rounded-md bg-brand-500 px-4 py-2 text-sm font-semibold text-white hover:bg-brand-700 disabled:opacity-60"
          disabled={loading}
        >
          {loading ? "Thinking..." : "Send"}
        </button>
      </form>

      {loading ? <StateMessage title="Loading response..." /> : null}
      {!loading && error ? <StateMessage title="Request failed" description={error} /> : null}
      {!loading && !error && answer ? (
        <div className="rounded-lg border border-slate-200 bg-white p-4">
          <p className="text-sm leading-6">{answer}</p>
        </div>
      ) : null}
      {!loading && !error && !answer ? (
        <StateMessage title="No responses yet" description="Send a prompt to test the backend chat route." />
      ) : null}
    </section>
  );
}
