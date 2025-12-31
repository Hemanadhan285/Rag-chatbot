"use client";

import { useState } from "react";

type Message = {
  role: "user" | "bot";
  content: string;
  sources?: string[];
};

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);

  const sendQuestion = async () => {
    if (!question.trim()) return;

    const userMessage: Message = {
      role: "user",
      content: question,
    };

    setMessages((prev) => [...prev, userMessage]);
    setLoading(true);
    setQuestion("");

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/chat?question=" + encodeURIComponent(question),
        { method: "POST" }
      );

      const data = await response.json();

      const botMessage: Message = {
      role: "bot",
      content:
        typeof data.answer === "string"
          ? data.answer
          : data.answer?.answer || "I don't know.",
      sources:
        data.sources || data.answer?.sources || [],
    };

      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "bot",
          content: "Something went wrong. Please try again.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="max-w-3xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-4">
        📄 Document Chatbot (RAG)
      </h1>

      {/* Chat window */}
      <div className="border rounded p-4 h-[500px] overflow-y-auto mb-4 bg-gray-50">
        {messages.map((msg, index) => (
          <div
            key={index}
            className={`mb-4 ${
              msg.role === "user" ? "text-right" : "text-left"
            }`}
          >
            <div
              className={`inline-block px-4 py-2 rounded-lg ${
                msg.role === "user"
                  ? "bg-black text-white"
                  : "bg-white border"
              }`}
            >
              {msg.content}
            </div>

            {/* Sources */}
            {msg.role === "bot" && msg.sources && msg.sources.length > 0 && (
              <div className="text-sm text-gray-500 mt-1">
                Sources: {msg.sources.join(", ")}
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="text-gray-500">Bot is thinking...</div>
        )}
      </div>

      {/* Input */}
      <div className="flex gap-2">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about the document..."
          className="flex-1 border rounded px-3 py-2"
        />
        <button
          onClick={sendQuestion}
          className="bg-black text-white px-4 rounded"
        >
          Send
        </button>
      </div>
    </main>
  );
}
