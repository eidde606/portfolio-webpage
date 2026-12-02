import { submitContactMessage } from "./submitContactMessage";

describe("submitContactMessage", () => {
  test("validates before invoking the injected sender", async () => {
    const sendMessage = jest.fn();
    const result = await submitContactMessage(
      { name: " ", email: "invalid", message: "" },
      sendMessage
    );

    expect(result).toEqual({
      status: "invalid",
      errors: {
        name: "Please enter your name.",
        email: "Please enter a valid email address.",
        message: "Please enter a message.",
      },
    });
    expect(sendMessage).not.toHaveBeenCalled();
  });

  test("trims valid message fields before sending", async () => {
    const sendMessage = jest.fn().mockResolvedValue(undefined);
    const result = await submitContactMessage(
      {
        name: " Eddie ",
        email: " eddie@example.com ",
        message: " Hello ",
      },
      sendMessage
    );

    expect(result).toEqual({ status: "sent" });
    expect(sendMessage).toHaveBeenCalledWith({
      name: "Eddie",
      email: "eddie@example.com",
      message: "Hello",
    });
  });

  test("propagates delivery failures for the application layer to handle", async () => {
    const error = new Error("Email delivery failed");
    const sendMessage = jest.fn().mockRejectedValue(error);

    await expect(
      submitContactMessage(
        { name: "Eddie", email: "eddie@example.com", message: "Hello" },
        sendMessage
      )
    ).rejects.toBe(error);
  });
});
