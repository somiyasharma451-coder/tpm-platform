import React from "react";
import { useState } from "react";
import { apiClient } from "../api/client";

export function AskBar() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const onAsk = async () => {
    if (!question.trim()) {
      return;
    }
    setLoading(true);
    setError("");
    try {
      const data = (await apiClient.askQuestion(question)) as { answer: string };
      setAnswer(data.answer);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ask request failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="panel">
      <div className="panel-title-row">
        <h2>Ask the Platform</h2>
        <span>Natural language query</span>
      </div>
      <div className="ask-row">
        <input
          className="ask-input"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Which team is furthest behind?"
        />
        <button className="ask-button" onClick={onAsk} disabled={loading}>
          {loading ? "Thinking..." : "Ask"}
        </button>
      </div>
      {error ? <p className="error-text">{error}</p> : null}
      {answer ? <p className="answer-text">{answer}</p> : <p className="hint-text">Try: "What is my highest sprint risk?"</p>}
    </section>
  );
}
