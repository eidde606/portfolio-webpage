export type ContactMessage = {
  name: string;
  email: string;
  message: string;
};

export type ContactField = keyof ContactMessage;
export type ContactErrors = Partial<Record<ContactField, string>>;

export function validateContactMessage(message: ContactMessage): ContactErrors {
  const errors: ContactErrors = {};
  const name = message.name.trim();
  const email = message.email.trim();
  const text = message.message.trim();

  if (!name) {
    errors.name = "Please enter your name.";
  } else if (name.length > 100) {
    errors.name = "Name must be 100 characters or fewer.";
  }

  if (!email) {
    errors.email = "Please enter your email address.";
  } else if (email.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    errors.email = "Please enter a valid email address.";
  }

  if (!text) {
    errors.message = "Please enter a message.";
  } else if (text.length > 5000) {
    errors.message = "Message must be 5,000 characters or fewer.";
  }

  return errors;
}
