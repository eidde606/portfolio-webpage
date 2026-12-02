import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { PageMeta } from "../../../shared/components/PageMeta";
import type { AskAssistant } from "../domain/assistantMessage";
import { useAssistantChat } from "../application/useAssistantChat";

const suggestedQuestions = [
  "What technologies does Eddie use in his projects?",
  "What is AI Marketing Studio?",
  "Why choose a modular monolith?",
  "What is Eddie's educational background?",
];

type AssistantPageProps = {
  askAssistant: AskAssistant;
};

export function AssistantPage({ askAssistant }: AssistantPageProps) {
  const [question, setQuestion] = useState("");
  const { messages, isLoading, error, sendMessage, clearConversation } =
    useAssistantChat(askAssistant);

  async function submitQuestion(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const submittedQuestion = question;
    setQuestion("");
    await sendMessage(submittedQuestion);
  }

  async function askSuggestedQuestion(suggestedQuestion: string) {
    if (isLoading) {
      return;
    }

    setQuestion("");
    await sendMessage(suggestedQuestion);
  }

  return (
    <>
      <PageMeta
        title="AI Portfolio Assistant"
        description="Ask questions about Eddie Nazario's public portfolio information and engineering projects."
        path="/ai-assistant"
      />
      <main className="page-wrap page-content assistant-page">
        <header className="page-heading assistant-heading">
          <p className="eyebrow">Portfolio assistant</p>
          <h1>Ask about the work.</h1>
          <p className="page-intro">
            Answers are generated from curated public portfolio information. When the
            assistant is unavailable, it will say so rather than simulate an answer.
          </p>
        </header>
        <section className="assistant-panel" aria-label="Portfolio AI assistant">
          <div className="assistant-panel-header">
            <div>
              <span className="assistant-indicator" aria-hidden="true" />
              <span>Portfolio knowledge assistant</span>
            </div>
            <button
              className="text-button"
              type="button"
              onClick={clearConversation}
              disabled={isLoading || messages.length === 0}
            >
              Clear conversation
            </button>
          </div>

          <div className="assistant-messages" aria-live="polite">
            {messages.length === 0 ? (
              <div className="assistant-welcome">
                <span className="assistant-welcome-mark" aria-hidden="true">
                  EN
                </span>
                <h2>What would you like to know?</h2>
                <p>
                  Ask about education, projects, technical focus, or engineering
                  decisions.
                </p>
                <div className="suggested-questions">
                  {suggestedQuestions.map((suggestedQuestion) => (
                    <button
                      className="suggested-question"
                      key={suggestedQuestion}
                      type="button"
                      disabled={isLoading}
                      onClick={() => void askSuggestedQuestion(suggestedQuestion)}
                    >
                      {suggestedQuestion}
                      <span aria-hidden="true">→</span>
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((message) => (
                <article
                  className={`chat-message chat-message-${message.role}`}
                  key={message.id}
                >
                  <span className="chat-message-label">
                    {message.role === "assistant" ? "Assistant" : "You"}
                  </span>
                  <p>{message.content}</p>
                  {message.sources && message.sources.length > 0 && (
                    <div className="source-list">
                      <span className="card-kicker">Sources</span>
                      {message.sources.map((source) => (
                        <Link
                          className="source-reference"
                          key={source.path}
                          to={source.path}
                        >
                          {source.title}
                        </Link>
                      ))}
                    </div>
                  )}
                </article>
              ))
            )}
            {isLoading && (
              <p className="assistant-loading" role="status">
                <span className="loading-indicator" aria-hidden="true" />
                Searching portfolio information…
              </p>
            )}
            {error && (
              <p className="assistant-error" role="alert">
                {error}
              </p>
            )}
          </div>

          <form className="assistant-form" onSubmit={submitQuestion}>
            <label className="visually-hidden" htmlFor="assistant-question">
              Ask a question about the portfolio
            </label>
            <textarea
              id="assistant-question"
              name="question"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Ask a question about projects, skills, or experience…"
              maxLength={1000}
              rows={2}
              disabled={isLoading}
              required
            />
            <div className="assistant-form-footer">
              <span>Answers are limited to public portfolio information.</span>
              <button
                className="button button-primary"
                type="submit"
                disabled={isLoading || !question.trim()}
              >
                {isLoading ? "Thinking…" : "Send"}
                <span aria-hidden="true">↑</span>
              </button>
            </div>
          </form>
        </section>
      </main>
    </>
  );
}
