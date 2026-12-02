import { validateContactMessage, type ContactMessage } from "../domain/contactMessage";

export type SendContactMessage = (message: ContactMessage) => Promise<unknown>;

export async function submitContactMessage(
  message: ContactMessage,
  sendMessage: SendContactMessage,
) {
  const errors = validateContactMessage(message);

  if (Object.keys(errors).length > 0) {
    return { status: "invalid" as const, errors };
  }

  await sendMessage({
    name: message.name.trim(),
    email: message.email.trim(),
    message: message.message.trim(),
  });

  return { status: "sent" as const };
}
