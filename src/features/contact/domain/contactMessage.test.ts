import { describe, expect, it } from "vitest";
import { validateContactMessage } from "./contactMessage";

describe("validateContactMessage", () => {
  it("requires a name, valid email address, and non-empty message", () => {
    expect(validateContactMessage({ name: " ", email: "bad", message: "" })).toEqual({
      name: "Please enter your name.",
      email: "Please enter a valid email address.",
      message: "Please enter a message.",
    });
  });

  it("accepts trimmed valid values and enforces field size limits", () => {
    expect(
      validateContactMessage({
        name: " Eddie ",
        email: " eddie@example.com ",
        message: " Hello ",
      }),
    ).toEqual({});

    expect(
      validateContactMessage({
        name: "E".repeat(101),
        email: "eddie@example.com",
        message: "M".repeat(5001),
      }),
    ).toMatchObject({
      name: "Name must be 100 characters or fewer.",
      message: "Message must be 5,000 characters or fewer.",
    });
  });
});
