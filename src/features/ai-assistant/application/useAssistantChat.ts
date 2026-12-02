import { useState } from "react";
import type { AskAssistant, AssistantMessage } from "../domain/assistantMessage";

const conversationLimit = 8;

function createMessage(
  role: AssistantMessage["role"],
  content: string,
  sources?: AssistantMessage["sources"],
): AssistantMessage {
  return {
    id: `${Date.now()}-${Math.random().toString(36).slice(2)}`,
    role,
    content,
    ...(sources ? { sources } : {}),
  };
}

export function useAssistantChat(askAssistant: AskAssistant) {
  const [messages, setMessages] = useState<AssistantMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  async function sendMessage(question: string) {
    const trimmedQuestion = question.trim();

    if (!trimmedQuestion || isLoading) {
      return;
    }

    const priorMessages = messages
      .filter((message) => message.role === "user" || message.role === "assistant")
      .slice(-conversationLimit)
      .map(({ role, content }) => ({ role, content }));

    setMessages((current) => [...current, createMessage("user", trimmedQuestion)]);
    setError("");
    setIsLoading(true);

    try {
      const reply = await askAssistant(trimmedQuestion, priorMessages);
      setMessages((current) => [
        ...current,
        createMessage("assistant", reply.answer, reply.sources),
      ]);
    } catch {
      setError(
        "The assistant is unavailable right now. Your question was not answered; please try again later.",
      );
    } finally {
      setIsLoading(false);
    }
  }

  function clearConversation() {
    if (isLoading) {
      return;
    }

    setMessages([]);
    setError("");
  }

  return {
    messages,
    isLoading,
    error,
    sendMessage,
    clearConversation,
  };
}
