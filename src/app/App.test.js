import React from "react";
import { act, Simulate } from "react-dom/test-utils";
import { createRoot } from "react-dom/client";
import { HelmetProvider } from "react-helmet-async";
import App from "./App";
import AssistantPage from "../features/ai/presentation/AssistantPage";
import { ContactPage } from "../features/contact/presentation/ContactPage";
import { PortfolioPage } from "../features/portfolio/presentation/PortfolioPage";

globalThis.IS_REACT_ACT_ENVIRONMENT = true;
window.scrollTo = jest.fn();

jest.mock("typewriter-effect", () => () => <span>Full-Stack Software Engineer</span>);

function render(element) {
  const container = document.createElement("div");
  document.body.appendChild(container);
  const root = createRoot(container);

  act(() => root.render(<HelmetProvider>{element}</HelmetProvider>));

  return {
    container,
    unmount() {
      act(() => root.unmount());
      container.remove();
    },
  };
}

describe("portfolio experience", () => {
  let mounted;

  afterEach(() => {
    mounted?.unmount();
    mounted = undefined;
    window.localStorage.clear();
    document.documentElement.removeAttribute("data-theme");
    document.body.classList.remove("ovhidden");
    window.innerWidth = 1024;
  });

  test("navigates from the home page to the existing portfolio route", () => {
    mounted = render(<App />);

    expect(mounted.container.textContent).toContain("Hi, I'm Eddie Nazario");

    act(() => {
      mounted.container
        .querySelector('a[href="/portfolio"]')
        .dispatchEvent(
          new MouseEvent("click", { bubbles: true, cancelable: true })
        );
    });

    expect(mounted.container.textContent).toContain("Projects");
    expect(mounted.container.textContent).toContain(
      "Production-style full-stack booking platform"
    );
  });

  test.each([
    ["about", "Who am I?"],
    ["contact", "Get in touch"],
    ["resume", "Download Resume"],
    ["ai", "NazborgAI"],
  ])("preserves the /%s route", (route, expectedContent) => {
    mounted = render(<App />);

    act(() => {
      mounted.container
        .querySelector(`a[href="/${route}"]`)
        .dispatchEvent(
          new MouseEvent("click", { bubbles: true, cancelable: true })
        );
    });

    expect(mounted.container.textContent).toContain(expectedContent);
  });

  test("updates the navigation lock and persists theme selection", () => {
    window.localStorage.removeItem("theme");
    mounted = render(<App />);

    const menuButton = mounted.container.querySelector(
      'button[aria-label="Open navigation menu"]'
    );
    act(() => menuButton.click());
    expect(document.body.classList.contains("ovhidden")).toBe(true);

    act(() => {
      mounted.container
        .querySelector('a[href="/about"]')
        .dispatchEvent(
          new MouseEvent("click", { bubbles: true, cancelable: true })
        );
    });
    expect(document.body.classList.contains("ovhidden")).toBe(false);

    act(() =>
      mounted.container
        .querySelector('button[aria-label="Toggle color theme"]')
        .click()
    );
    expect(document.documentElement.getAttribute("data-theme")).toBe("dark");
  });

  test("renders all portfolio projects and their existing destinations", () => {
    mounted = render(<PortfolioPage />);

    expect(mounted.container.querySelectorAll(".po_item")).toHaveLength(4);
    expect(
      [...mounted.container.querySelectorAll(".po_item a")].map(
        (link) => link.href
      )
    ).toEqual([
      "https://pelukita-frontend.onrender.com/",
      "https://golden-seahorse-850414.netlify.app/",
      "https://jocular-melomakarona-435b13.netlify.app/",
      "https://nazborttech.com/",
    ]);
  });

  test("retains required contact form fields", () => {
    mounted = render(<ContactPage sendMessage={jest.fn()} />);

    const form = mounted.container.querySelector("form");
    expect(form.elements.name.required).toBe(true);
    expect(form.elements.email.required).toBe(true);
    expect(form.elements.message.required).toBe(true);
    expect(form.checkValidity()).toBe(false);
  });

  test("validates contact fields before attempting delivery", async () => {
    const sendMessage = jest.fn();
    mounted = render(<ContactPage sendMessage={sendMessage} />);

    await act(async () => {
      Simulate.submit(mounted.container.querySelector("form"));
      await Promise.resolve();
    });

    expect(sendMessage).not.toHaveBeenCalled();
    expect(mounted.container.textContent).toContain(
      "Please correct the highlighted fields."
    );
    expect(mounted.container.querySelector("#name-error")).not.toBeNull();
    expect(mounted.container.querySelector("#email-error")).not.toBeNull();
    expect(mounted.container.querySelector("#message-error")).not.toBeNull();
  });

  test("shows a recoverable error when contact delivery fails", async () => {
    const sendMessage = jest
      .fn()
      .mockRejectedValue(new Error("provider-specific details"));
    mounted = render(<ContactPage sendMessage={sendMessage} />);

    act(() => {
      Simulate.change(mounted.container.querySelector("#name"), {
        target: { name: "name", value: "Eddie" },
      });
      Simulate.change(mounted.container.querySelector("#email"), {
        target: { name: "email", value: "eddie@example.com" },
      });
      Simulate.change(mounted.container.querySelector("#message"), {
        target: { name: "message", value: "Hello" },
      });
    });

    await act(async () => {
      Simulate.submit(mounted.container.querySelector("form"));
      await Promise.resolve();
      await Promise.resolve();
    });

    expect(sendMessage).toHaveBeenCalledTimes(1);
    expect(mounted.container.textContent).toContain(
      "Your message could not be sent."
    );
    expect(mounted.container.textContent).not.toContain(
      "provider-specific details"
    );
  });

  test("renders the existing external AI assistant embed", () => {
    window.innerWidth = 375;
    mounted = render(
      <AssistantPage assistantUrl="https://resume-chatbot-gnpn.onrender.com" />
    );

    const iframe = mounted.container.querySelector(
      'iframe[title="Resume Chatbot"]'
    );
    expect(iframe).not.toBeNull();
    expect(iframe.src).toBe("https://resume-chatbot-gnpn.onrender.com/");
    expect(iframe.style.height).toBe("500px");

    act(() => {
      window.innerWidth = 1200;
      window.dispatchEvent(new Event("resize"));
    });
    expect(iframe.style.height).toBe("700px");
  });
});
