import type {
  AskAssistant,
  AssistantReply,
  AssistantSource,
} from "../domain/assistantMessage";

const apiBaseUrl =
  import.meta.env.VITE_ASSISTANT_API_BASE_URL?.replace(/\/+$/, "") ?? "";
const requestTimeoutMs = 20_000;

function isAssistantSource(value: unknown): value is AssistantSource {
  if (typeof value !== "object" || value === null) {
    return false;
  }

  return (
    "title" in value &&
    typeof value.title === "string" &&
    value.title.trim().length > 0 &&
    "path" in value &&
    typeof value.path === "string" &&
    value.path.startsWith("/") &&
    !value.path.startsWith("//")
  );
}

function parseAssistantReply(value: unknown): AssistantReply {
  if (
    typeof value !== "object" ||
    value === null ||
    !("answer" in value) ||
    typeof value.answer !== "string" ||
    !("sources" in value) ||
    !Array.isArray(value.sources) ||
    !value.sources.every(isAssistantSource)
  ) {
    throw new Error("The assistant returned an invalid response.");
  }

  return {
    answer: value.answer,
    sources: value.sources,
  };
}

export const askPortfolioAssistant: AskAssistant = async (question, conversation) => {
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), requestTimeoutMs);

  try {
    const response = await fetch(`${apiBaseUrl}/api/v1/assistant/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, conversation }),
      signal: controller.signal,
    });

    if (!response.ok) {
      throw new Error(`Assistant request failed with status ${response.status}.`);
    }

    return parseAssistantReply(await response.json());
  } finally {
    window.clearTimeout(timeoutId);
  }
};
