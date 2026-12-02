import { useState } from "react";
import { submitContactMessage } from "./submitContactMessage";

const initialValues = { name: "", email: "", message: "" };

export function useContactForm(sendMessage) {
  const [values, setValues] = useState(initialValues);
  const [errors, setErrors] = useState({});
  const [status, setStatus] = useState({ type: "idle", message: "" });
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleChange(event) {
    const { name, value } = event.target;
    setValues((current) => ({ ...current, [name]: value }));
    setErrors((current) => ({ ...current, [name]: undefined }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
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
        message: "Your message was sent. I look forward to reading it.",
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

  function dismissStatus() {
    setStatus({ type: "idle", message: "" });
  }

  return {
    values,
    errors,
    status,
    isSubmitting,
    handleChange,
    handleSubmit,
    dismissStatus,
  };
}
