import { validateContactMessage } from "../domain/validateContactMessage";

export async function submitContactMessage(message, sendMessage) {
  const errors = validateContactMessage(message);

  if (Object.keys(errors).length > 0) {
    return { status: "invalid", errors };
  }

  await sendMessage({
    name: message.name.trim(),
    email: message.email.trim(),
    message: message.message.trim(),
  });

  return { status: "sent" };
}
