import { apiRequest } from "./apiClient";
import type { ChatRequest, ChatResponse } from "../types/chat";

export function chat(prompt: string): Promise<ChatResponse> {
  const payload: ChatRequest = { prompt };
  return apiRequest<ChatResponse>("/chat", { method: "POST", body: payload });
}
