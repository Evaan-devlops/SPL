import { useState } from "react";
import { chat } from "../services/chatService";

export function useChat() {
  const [answer, setAnswer] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  async function sendPrompt(prompt: string) {
    setLoading(true);
    setError(null);
    try {
      const data = await chat(prompt);
      setAnswer(data.answer);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  return { answer, loading, error, sendPrompt };
}
