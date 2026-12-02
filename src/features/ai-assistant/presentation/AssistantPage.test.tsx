import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { renderWithHelmet } from "../../../test/render";
import { AssistantPage } from "./AssistantPage";

describe("AssistantPage", () => {
  it("does not simulate a response when the backend is unavailable", async () => {
    const user = userEvent.setup();
    const askAssistant = vi.fn().mockRejectedValue(new Error("network error"));
    renderWithHelmet(<AssistantPage askAssistant={askAssistant} />);

    await user.type(
      screen.getByRole("textbox", { name: "Ask a question about the portfolio" }),
      "What does Eddie build?",
    );
    await user.click(screen.getByRole("button", { name: "Send" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      /assistant is unavailable/i,
    );
    expect(screen.queryByText(/Eddie builds/i)).not.toBeInTheDocument();
    expect(askAssistant).toHaveBeenCalledWith("What does Eddie build?", []);
  });

  it("renders source references supplied by the backend", async () => {
    const user = userEvent.setup();
    const askAssistant = vi.fn().mockResolvedValue({
      answer: "Eddie studied software engineering.",
      sources: [{ title: "Education", path: "education.md" }],
    });
    renderWithHelmet(<AssistantPage askAssistant={askAssistant} />);

    await user.click(
      screen.getByRole("button", {
        name: /What is Eddie's educational background/i,
      }),
    );

    expect(
      await screen.findByText("Eddie studied software engineering."),
    ).toBeInTheDocument();
    expect(screen.getByText("Education")).toBeInTheDocument();
  });
});
