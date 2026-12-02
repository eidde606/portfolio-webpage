import * as emailjs from "emailjs-com";
import { contactInfo } from "../config/contactInfo";
import { emailJsConfiguration } from "../config/emailJsConfiguration";

export function sendContactMessage({ email, name, message }) {
  return emailjs.send(
    emailJsConfiguration.serviceId,
    emailJsConfiguration.templateId,
    {
      user_email: email,
      user_name: name,
      to_name: contactInfo.email,
      message,
    },
    emailJsConfiguration.publicKey
  );
}
