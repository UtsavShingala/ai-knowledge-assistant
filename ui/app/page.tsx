"use client";

import { useEffect, useRef, useState } from "react";
import { ask, newId, type ChatMessage } from "./lib/api";
import { Message } from "./components/Message";
import { ChatInput } from "./components/ChatInput";

const EXAMPLE_QUESTIONS = [
  "How do I submit a science based target to SBTi?",
  "What are your payment terms?",
  "Explain Scope 3 categories",
];

export default function HomePage() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, loading]);

  async function handleSend(question: string) {
    setMessages((m) => [
      ...m,
      { id: newId(), role: "user", content: question },
    ]);
    setLoading(true);

    try {
      const res = await ask(question);
      setMessages((m) => [
        ...m,
        {
          id: newId(),
          role: "assistant",
          content: res.answer,
          citations: res.citations,
          latencyMs: res.latency_ms,
        },
      ]);
    } catch (err) {
      const detail = err instanceof Error ? err.message : "Request failed";
      setMessages((m) => [
        ...m,
        {
          id: newId(),
          role: "assistant",
          content: "",
          error: detail,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function clearChat() {
    setMessages([]);
  }

  const isEmpty = messages.length === 0 && !loading;

  return (
    <main className="chat">
      <header className="chat-header">
        <div>
          <h1>AI Knowledge Assistant</h1>
          <p className="subtitle">
            Ask anything about Verdant Edge services, SOPs, and technical guides
          </p>
        </div>
        <button
          type="button"
          className="header-clear"
          onClick={clearChat}
          disabled={messages.length === 0 || loading}
          aria-label="Clear conversation"
        >
          Clear
        </button>
      </header>

      <section className="chat-messages" aria-live="polite">
        {isEmpty && (
          <div className="empty-state">
            <p>Start with a question, for example:</p>
            <ul>
              {EXAMPLE_QUESTIONS.map((q) => (
                <li key={q}>&ldquo;{q}&rdquo;</li>
              ))}
            </ul>
          </div>
        )}

        {messages.map((m) => (
          <Message key={m.id} message={m} />
        ))}

        {loading && (
          <div className="message assistant" aria-label="Assistant is typing">
            <div className="bubble loading">
              <span className="dot" />
              <span className="dot" />
              <span className="dot" />
            </div>
          </div>
        )}

        <div ref={endRef} />
      </section>

      <footer className="chat-footer">
        <ChatInput onSend={handleSend} disabled={loading} />
      </footer>
    </main>
  );
}
