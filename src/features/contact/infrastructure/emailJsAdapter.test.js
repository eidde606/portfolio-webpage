import * as emailjs from "emailjs-com";
import { sendContactMessage } from "./emailJsAdapter";
import { emailJsConfiguration } from "../config/emailJsConfiguration";
import { contactInfo } from "../config/contactInfo";

jest.mock("emailjs-com", () => ({ send: jest.fn() }));

describe("EmailJS contact adapter", () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  test("maps contact data into the configured email template", async () => {
    emailjs.send.mockResolvedValue({ status: 200 });

    await sendContactMessage({
      name: "Eddie",
      email: "eddie@example.com",
      message: "Hello",
    });

    expect(emailjs.send).toHaveBeenCalledWith(
      emailJsConfiguration.serviceId,
      emailJsConfiguration.templateId,
      {
        user_email: "eddie@example.com",
        user_name: "Eddie",
        to_name: contactInfo.email,
        message: "Hello",
      },
      emailJsConfiguration.publicKey
    );
  });

  test("propagates EmailJS failures to the application layer", async () => {
    const error = new Error("EmailJS unavailable");
    emailjs.send.mockRejectedValue(error);

    await expect(
      sendContactMessage({
        name: "Eddie",
        email: "eddie@example.com",
        message: "Hello",
      })
    ).rejects.toBe(error);
  });
});
