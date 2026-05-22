import type { ChatMessage } from "../lib/api";
import { Citations } from "./Citations";

export function Message({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";
  const hasCitations =
    !isUser && message.citations && message.citations.length > 0;

  return (
    <div className={`message ${isUser ? "user" : "assistant"}`}>
      <div className="bubble">
        {message.error ? (
          <span className="error">Error: {message.error}</span>
        ) : (
          <p className="text">{message.content}</p>
        )}
      </div>
      {hasCitations && (
        <Citations
          citations={message.citations!}
          latencyMs={message.latencyMs}
        />
      )}
    </div>
  );
}
