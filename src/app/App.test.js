import React from "react";
import { act } from "react-dom/test-utils";
import { createRoot } from "react-dom/client";
import App from "./App";
import AIChat from "../pages/ai/AIChat";
import { ContactUs } from "../pages/contact";
import { Portfolio } from "../pages/portfolio";

globalThis.IS_REACT_ACT_ENVIRONMENT = true;
window.scrollTo = jest.fn();

jest.mock("typewriter-effect", () => () => <span>Full-Stack Software Engineer</span>);

function render(element) {
  const container = document.createElement("div");
  document.body.appendChild(container);
  const root = createRoot(container);

  act(() => root.render(element));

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
  });

  test("navigates from the home page to the existing portfolio route", () => {
    mounted = render(<App />);

    expect(mounted.container.textContent).toContain("Hi, I'm Eddie Nazario");

    act(() => {
      mounted.container
        .querySelector('a[href="/portfolio"]')
        .dispatchEvent(new MouseEvent("click", { bubbles: true }));
    });

    expect(mounted.container.textContent).toContain("Projects");
    expect(mounted.container.textContent).toContain(
      "Production-style full-stack booking platform"
    );
  });

  test("renders all portfolio projects and their existing destinations", () => {
    mounted = render(<Portfolio />);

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
    mounted = render(<ContactUs />);

    const form = mounted.container.querySelector("form");
    expect(form.elements.name.required).toBe(true);
    expect(form.elements.email.required).toBe(true);
    expect(form.elements.message.required).toBe(true);
    expect(form.checkValidity()).toBe(false);
  });

  test("renders the existing external AI assistant embed", () => {
    mounted = render(<AIChat />);

    const iframe = mounted.container.querySelector(
      'iframe[title="Resume Chatbot"]'
    );
    expect(iframe).not.toBeNull();
    expect(iframe.src).toBe("https://resume-chatbot-gnpn.onrender.com/");
  });
});
