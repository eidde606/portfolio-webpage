import { useState, type ChangeEvent, type FormEvent } from "react";
import { submitContactMessage, type SendContactMessage } from "./submitContactMessage";
import type {
  ContactErrors,
  ContactMessage,
  ContactField,
} from "../domain/contactMessage";

const initialValues: ContactMessage = {
  name: "",
  email: "",
  message: "",
};

type ContactStatus = {
  type: "idle" | "invalid" | "success" | "error";
  message: string;
};

export function useContactForm(sendMessage: SendContactMessage) {
  const [values, setValues] = useState(initialValues);
  const [errors, setErrors] = useState<ContactErrors>({});
  const [status, setStatus] = useState<ContactStatus>({
    type: "idle",
    message: "",
  });
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleChange(event: ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) {
    const fieldName = event.target.name;

    if (fieldName !== "name" && fieldName !== "email" && fieldName !== "message") {
      return;
    }

    const field: ContactField = fieldName;
    const { value } = event.target;
    setValues((current) => ({ ...current, [field]: value }));
    setErrors((current) => ({ ...current, [field]: undefined }));
    setStatus({ type: "idle", message: "" });
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (isSubmitting) {
      return;
    }

    setErrors({});
    setStatus({ type: "idle", message: "" });
    setIsSubmitting(true);

    try {
      const result = await submitContactMessage(values, sendMessage);

      if (result.status === "invalid") {
        setErrors(result.errors);
        setStatus({
          type: "invalid",
          message: "Please correct the highlighted fields.",
        });
        return;
      }

      setValues(initialValues);
      setStatus({
        type: "success",
        message: "Your message was sent. Thank you for getting in touch.",
      });
    } catch {
      setStatus({
        type: "error",
        message:
          "Your message could not be sent. Please try again or email me directly.",
      });
    } finally {
      setIsSubmitting(false);
    }
  }

  function reportBotSubmission() {
    setStatus({
      type: "error",
      message: "Please leave the verification field empty and try again.",
    });
  }

  return {
    values,
    errors,
    status,
    isSubmitting,
    handleChange,
    handleSubmit,
    reportBotSubmission,
  };
}
