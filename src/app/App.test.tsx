import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import App from "./App";

describe("portfolio experience", () => {
  it("renders the new homepage and navigates to featured projects", async () => {
    const user = userEvent.setup();
    render(<App />);

    expect(
      screen.getByRole("heading", {
        name: /building software\. engineering intelligence\./i,
      }),
    ).toBeInTheDocument();

    await user.click(screen.getByRole("link", { name: "Projects" }));

    expect(
      screen.getByRole("heading", { name: "Projects & case studies" }),
    ).toBeInTheDocument();
    expect(screen.getByText("AI Marketing Studio")).toBeInTheDocument();
    expect(screen.getAllByText("In development")).toHaveLength(2);
  });

  it("preserves the former project and assistant URLs with redirects", () => {
    window.history.pushState({}, "", "/portfolio");
    const { unmount } = render(<App />);
    expect(
      screen.getByRole("heading", { name: "Projects & case studies" }),
    ).toBeInTheDocument();

    unmount();
    window.history.pushState({}, "", "/ai");
    render(<App />);
    expect(
      screen.getByRole("heading", { name: "Ask about the work." }),
    ).toBeInTheDocument();
  });

  it("opens and closes the mobile navigation accessibly", async () => {
    const user = userEvent.setup();
    render(<App />);
    const menuButton = screen.getByRole("button", {
      name: "Open navigation menu",
    });

    expect(menuButton).toHaveAttribute("aria-expanded", "false");
    await user.click(menuButton);
    expect(menuButton).toHaveAttribute("aria-expanded", "true");
    await user.click(screen.getByRole("link", { name: "Education" }));
    expect(
      screen.getByRole("heading", { name: "A foundation in software engineering." }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Open navigation menu" }),
    ).toHaveAttribute("aria-expanded", "false");
  });
});
