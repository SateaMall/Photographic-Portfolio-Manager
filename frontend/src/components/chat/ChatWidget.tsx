import { useEffect, useRef, useState } from "react";
import type { FormEvent, KeyboardEvent, ReactNode } from "react";
import { IoChatbubbleEllipsesOutline, IoClose, IoSend, IoStop } from "react-icons/io5";

import { streamChat } from "../../api/chat";
import "./ChatWidget.css";

const MAX_QUESTION_LENGTH = 500; // same limit as rag-service

type ChatMessage = {
  id: number;
  role: "user" | "assistant";
  text: string;
  status: "streaming" | "done" | "stopped" | "error";
  note?: string; // shown under the text: "Stopped." or an error message
};

// The model writes button names in **bold**: show them in bold without a Markdown library.
// split() with a capture group puts the bold parts at the odd positions of the array.
function renderBold(text: string): ReactNode[] {
  return text.split(/\*\*(.+?)\*\*/g).map((part, index) =>
    index % 2 === 1 ? <strong key={index}>{part}</strong> : part,
  );
}

export function ChatWidget() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);
  const abortRef = useRef<AbortController | null>(null);
  const nextIdRef = useRef(0);
  const listRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Keep the newest text in view while the answer streams in.
  useEffect(() => {
    const list = listRef.current;
    if (list) list.scrollTop = list.scrollHeight;
  }, [messages, open]);

  // Put the cursor in the input when the panel opens and after each answer.
  useEffect(() => {
    if (open && !busy) inputRef.current?.focus();
  }, [open, busy]);

  // Leaving the page cancels a running answer, which frees the model on the server.
  useEffect(() => () => abortRef.current?.abort(), []);

  function updateMessage(id: number, change: (message: ChatMessage) => ChatMessage) {
    setMessages((current) => current.map((message) => (message.id === id ? change(message) : message)));
  }

  async function ask(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = question.trim();
    if (!text || busy) return;

    const questionId = nextIdRef.current++;
    const answerId = nextIdRef.current++;
    setMessages((current) => [
      ...current,
      { id: questionId, role: "user", text, status: "done" },
      { id: answerId, role: "assistant", text: "", status: "streaming" },
    ]);
    setQuestion("");
    setBusy(true);

    const controller = new AbortController();
    abortRef.current = controller;
    try {
      await streamChat(
        text,
        (piece) => updateMessage(answerId, (message) => ({ ...message, text: message.text + piece })),
        controller.signal,
      );
      updateMessage(answerId, (message) => ({ ...message, status: "done" }));
    } catch (error) {
      if (controller.signal.aborted) {
        updateMessage(answerId, (message) => ({ ...message, status: "stopped", note: "Stopped." }));
      } else {
        const note = error instanceof Error ? error.message : "Something went wrong. Please try again.";
        updateMessage(answerId, (message) => ({ ...message, status: "error", note }));
      }
    } finally {
      abortRef.current = null;
      setBusy(false);
    }
  }

  function stop() {
    abortRef.current?.abort();
  }

  function close() {
    abortRef.current?.abort();
    setOpen(false);
  }

  function closeOnEscape(event: KeyboardEvent<HTMLElement>) {
    if (event.key === "Escape") close();
  }

  return (
    <div className={`chat-widget${open ? " chat-widget--open" : ""}`}>
      {open && (
        <section className="chat-widget__panel" role="dialog" aria-label="LetMeLens assistant" onKeyDown={closeOnEscape}>
          <header className="chat-widget__header">
            <div>
              <p className="chat-widget__title">LetMeLens assistant</p>
              <p className="chat-widget__subtitle">Answers from the LetMeLens help pages</p>
            </div>
            <button type="button" className="chat-widget__close" onClick={close} aria-label="Close the assistant">
              <IoClose aria-hidden="true" />
            </button>
          </header>

          <div className="chat-widget__messages" ref={listRef} aria-live="polite">
            {messages.length === 0 && (
              <p className="chat-widget__intro">
                Ask how to use LetMeLens, or about its creator. Each question is answered on its own, so
                include the details every time. Answers can contain mistakes. Please don't share personal
                information.
              </p>
            )}

            {messages.map((message) => (
              <div key={message.id} className={`chat-widget__message chat-widget__message--${message.role}`}>
                {message.text && <p className="chat-widget__text">{renderBold(message.text)}</p>}
                {message.status === "streaming" && !message.text && (
                  <span className="chat-widget__typing" role="status" aria-label="The assistant is writing">
                    <span />
                    <span />
                    <span />
                  </span>
                )}
                {message.note && (
                  <p className={`chat-widget__note chat-widget__note--${message.status}`}>{message.note}</p>
                )}
              </div>
            ))}
          </div>

          <form className="chat-widget__form" onSubmit={ask}>
            <label htmlFor="chat-widget-question" className="visually-hidden">
              Your question
            </label>
            <input
              id="chat-widget-question"
              ref={inputRef}
              className="chat-widget__input"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              maxLength={MAX_QUESTION_LENGTH}
              placeholder={busy ? "Writing the answer…" : "Ask a question…"}
              autoComplete="off"
              disabled={busy}
            />
            {busy ? (
              <button type="button" className="chat-widget__send" onClick={stop} aria-label="Stop the answer">
                <IoStop aria-hidden="true" />
              </button>
            ) : (
              <button type="submit" className="chat-widget__send" disabled={!question.trim()} aria-label="Send the question">
                <IoSend aria-hidden="true" />
              </button>
            )}
          </form>
        </section>
      )}

      <button
        type="button"
        className="chat-widget__toggle"
        onClick={open ? close : () => setOpen(true)}
        aria-expanded={open}
        aria-label={open ? "Close the assistant" : "Open the LetMeLens assistant"}
      >
        {open ? <IoClose aria-hidden="true" /> : <IoChatbubbleEllipsesOutline aria-hidden="true" />}
      </button>
    </div>
  );
}
