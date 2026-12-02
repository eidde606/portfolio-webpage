import emailjs from "@emailjs/browser";
import { contactInfo } from "../content/contactInfo";
import { emailJsConfiguration } from "./emailJsConfiguration";
import type { ContactMessage } from "../domain/contactMessage";

export async function sendContactMessage({
  email,
  name,
  message,
}: ContactMessage): Promise<void> {
  await emailjs.send(
    emailJsConfiguration.serviceId,
    emailJsConfiguration.templateId,
    {
      user_email: email,
      user_name: name,
      to_name: contactInfo.email,
      message,
    },
    emailJsConfiguration.publicKey,
  );
}
