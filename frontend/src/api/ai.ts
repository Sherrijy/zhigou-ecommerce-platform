import { ChatMessage, Conversation } from "../types";
import { API_BASE, apiUrl, authHeaders, rawRequest } from "./client";

const AI_API_BASE = import.meta.env.VITE_AI_API_BASE || API_BASE;

export function listConversations() {
  return rawRequest<Conversation[]>("/api/ai/conversations", {}, AI_API_BASE);
}

export function createConversation() {
  return rawRequest<Conversation>("/api/ai/conversations", { method: "POST" }, AI_API_BASE);
}

export function getConversationMessages(conversationId: string) {
  return rawRequest<ChatMessage[]>(`/api/ai/conversations/${conversationId}/messages`, {}, AI_API_BASE);
}

export function deleteConversation(conversationId: string) {
  return rawRequest<{ success: boolean }>(`/api/ai/conversations/${conversationId}`, { method: "DELETE" }, AI_API_BASE);
}

export async function streamChat(params: {
  conversation_id?: string;
  message: string;
  onStage?: (data: { stage?: string; detail?: string }) => void;
  onToken?: (text: string) => void;
  onDone?: (data: { conversation_id: string; route?: string }) => void;
  onError?: (message: string) => void;
}) {
  const response = await fetch(apiUrl("/api/ai/chat/stream", AI_API_BASE), {
    method: "POST",
    headers: {
      ...authHeaders(),
      "Content-Type": "application/json",
      Accept: "text/event-stream",
    },
    body: JSON.stringify({
      conversation_id: params.conversation_id,
      message: params.message,
    }),
  });

  if (!response.ok || !response.body) {
    throw new Error(`请求失败：${response.status}`);
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const events = buffer.split("\n\n");
    buffer = events.pop() || "";

    for (const raw of events) {
      const lines = raw.split("\n");
      const event = lines.find((line) => line.startsWith("event: "))?.slice(7);
      const dataLine = lines.find((line) => line.startsWith("data: "));
      if (!event || !dataLine) continue;

      try {
        const data = JSON.parse(dataLine.slice(6));
        if (event === "stage") params.onStage?.(data);
        if (event === "token") params.onToken?.(data.text || "");
        if (event === "done") params.onDone?.(data);
        if (event === "error") params.onError?.(data.message || "智能客服暂时不可用");
      } catch {
        params.onError?.("智能客服回复异常，请稍后重试");
      }
    }
  }
}
