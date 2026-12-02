import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { renderWithHelmet } from "../../../test/render";
import { ContactPage } from "./ContactPage";

describe("ContactPage", () => {
  it("shows field errors without sending an invalid message", async () => {
    const user = userEvent.setup();
    const sendMessage = vi.fn().mockResolvedValue(undefined);
    renderWithHelmet(<ContactPage sendMessage={sendMessage} />);

    await user.click(screen.getByRole("button", { name: "Send message" }));

    expect(await screen.findByText("Please enter your name.")).toBeInTheDocument();
    expect(screen.getByText("Please enter your email address.")).toBeInTheDocument();
    expect(screen.getByText("Please enter a message.")).toBeInTheDocument();
    expect(sendMessage).not.toHaveBeenCalled();
  });

  it("sends trimmed values and reports success", async () => {
    const user = userEvent.setup();
    const sendMessage = vi.fn().mockResolvedValue(undefined);
    renderWithHelmet(<ContactPage sendMessage={sendMessage} />);

    await user.type(screen.getByLabelText("Name"), " Eddie ");
    await user.type(screen.getByLabelText("Email"), "eddie@example.com");
    await user.type(screen.getByLabelText("Message"), " Hello there ");
    await user.click(screen.getByRole("button", { name: "Send message" }));

    expect(
      await screen.findByText("Your message was sent. Thank you for getting in touch."),
    ).toBeInTheDocument();
    expect(sendMessage).toHaveBeenCalledWith({
      name: "Eddie",
      email: "eddie@example.com",
      message: "Hello there",
    });
  });

  it("shows a safe error when EmailJS rejects a request", async () => {
    const user = userEvent.setup();
    const sendMessage = vi
      .fn()
      .mockRejectedValue(new Error("provider-specific details"));
    renderWithHelmet(<ContactPage sendMessage={sendMessage} />);

    await user.type(screen.getByLabelText("Name"), "Eddie");
    await user.type(screen.getByLabelText("Email"), "eddie@example.com");
    await user.type(screen.getByLabelText("Message"), "Hello");
    await user.click(screen.getByRole("button", { name: "Send message" }));

    expect(
      await screen.findByText(/Your message could not be sent/),
    ).toBeInTheDocument();
    expect(screen.queryByText("provider-specific details")).not.toBeInTheDocument();
  });
});
