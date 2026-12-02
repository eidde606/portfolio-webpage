const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function validateContactMessage({ name, email, message }) {
  const errors = {};

  if (!name.trim()) {
    errors.name = "Please enter your name.";
  }

  if (!email.trim() || !emailPattern.test(email.trim())) {
    errors.email = "Please enter a valid email address.";
  }

  if (!message.trim()) {
    errors.message = "Please enter a message.";
  }

  return errors;
}
