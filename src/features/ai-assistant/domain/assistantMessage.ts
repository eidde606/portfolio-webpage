export type AssistantRole = "user" | "assistant";

export type AssistantMessage = {
  id: string;
  role: AssistantRole;
  content: string;
  sources?: AssistantSource[];
};

export type AssistantSource = {
  title: string;
  path: string;
};

export type AssistantReply = {
  answer: string;
  sources: AssistantSource[];
};

export type AskAssistant = (
  question: string,
  conversation: Array<Pick<AssistantMessage, "role" | "content">>,
) => Promise<AssistantReply>;
