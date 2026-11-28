import { HttpError } from "./http";
import type { ChatEvent } from "../types/types";

// Relative on purpose: in dev the Vite proxy sends it to rag-service, in production Nginx does.
// API_BASE is not used because in dev it points to the Spring Boot backend.
const CHAT_PATH = "/api/chat";

// Always on in dev. In a production build, only when built with VITE_CHAT_ENABLED=true,
// so the button does not appear before rag-service is deployed behind Nginx.
export const CHAT_ENABLED = import.meta.env.DEV || import.meta.env.VITE_CHAT_ENABLED === "true";

function chatErrorMessage(status: number, body: string): string {
  if (status === 422) {
    return "Please type a question of 500 characters or less.";
  }
  if (status === 429) {
    return "Too many questions in a short time. Please wait a minute and try again.";
  }
  try {
    const parsed = JSON.parse(body) as { detail?: unknown };
    if (typeof parsed.detail === "string") {
      return parsed.detail;
    }
  } catch {
    // Not JSON, for example an HTML error page from a proxy.
  }
  return "The assistant is unavailable right now. Please try again later.";
}

/**
 * Sends one question and calls onToken with each piece of the answer as it arrives.
 * Resolves when the answer is complete. Rejects with a readable message otherwise,
 * or with the abort error when `signal` is aborted (Stop button, panel closed).
 */
export async function streamChat(
  question: string,
  onToken: (text: string) => void,
  signal: AbortSignal,
): Promise<void> {
  let res: Response;
  try {
    res = await fetch(CHAT_PATH, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/x-ndjson" },
      body: JSON.stringify({ question }),
      credentials: "omit", // the assistant does not need to know who is asking
      signal,
    });
  } catch (error) {
    if (signal.aborted) throw error;
    throw new Error("Can't reach the assistant. Check your connection and try again.");
  }

  if (!res.ok || !res.body) {
    const body = await res.text().catch(() => "");
    throw new HttpError(res.status, res.statusText, chatErrorMessage(res.status, body), body);
  }

  const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  while (true) {
    const { value, done } = await reader.read().catch((error: unknown) => {
      if (signal.aborted) throw error;
      throw new Error("The connection was lost. Please try again.");
    });
    if (done) break;

    buffer += value;
    const lines = buffer.split("\n");
    buffer = lines.pop() ?? ""; // the last piece can be a line that has not fully arrived yet

    for (const line of lines) {
      if (!line.trim()) continue;
      const event = JSON.parse(line) as ChatEvent;
      if (event.type === "token") onToken(event.text);
      else if (event.type === "error") throw new Error(event.message);
      else if (event.type === "done") return;
      // "sources" is not shown in the widget yet.
    }
  }
  throw new Error("The answer was cut off. Please try again.");
}
