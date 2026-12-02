import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

test("homepage presents the engineering portfolio and key actions", async ({
  page,
}) => {
  await page.goto("/");

  await expect(
    page.getByRole("heading", {
      level: 1,
      name: "Building software. Engineering intelligence.",
    }),
  ).toBeVisible();
  await expect(page.getByRole("link", { name: /Explore projects/ })).toHaveAttribute(
    "href",
    "/projects",
  );
  await expect(page.getByRole("link", { name: /Download résumé/ })).toHaveAttribute(
    "href",
    "/resume",
  );
});

test("portfolio routes load directly and legacy routes redirect", async ({ page }) => {
  const routes = [
    ["/about", "Software engineering with a practical point of view."],
    ["/projects", "Projects & case studies"],
    ["/projects/ai-marketing-studio", "AI Marketing Studio"],
    ["/expertise", "Engineering first. Technology second."],
    ["/education", "A foundation in software engineering."],
    ["/ai-assistant", "Ask about the work."],
    ["/contact", "Have a thoughtful problem to solve?"],
    ["/resume", "Professional background"],
  ] as const;

  for (const [path, heading] of routes) {
    await page.goto(path);
    await expect(page.getByRole("heading", { level: 1, name: heading })).toBeVisible();
  }

  await page.goto("/portfolio");
  await expect(page).toHaveURL(/\/projects$/);
  await page.goto("/ai");
  await expect(page).toHaveURL(/\/ai-assistant$/);
});

test("mobile navigation opens, navigates, and closes", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");

  const menuButton = page.getByRole("button", {
    name: "Open navigation menu",
  });
  await expect(menuButton).toBeVisible();
  await menuButton.click();
  await expect(page.getByRole("navigation", { name: "Main navigation" })).toBeVisible();
  await page.getByRole("navigation").getByRole("link", { name: "Projects" }).click();
  await expect(page).toHaveURL(/\/projects$/);
  await expect(
    page.getByRole("button", { name: "Open navigation menu" }),
  ).toHaveAttribute("aria-expanded", "false");
});

test("assistant sources are displayed and backend failures are explicit", async ({
  page,
}) => {
  await page.route("**/api/v1/assistant/ask", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        answer: "The portfolio describes AI Marketing Studio as in development.",
        sources: [
          {
            title: "AI Marketing Studio",
            path: "/projects/ai-marketing-studio",
          },
        ],
      }),
    });
  });

  await page.goto("/ai-assistant");
  await page
    .getByLabel("Ask a question about the portfolio")
    .fill("What is AI Marketing Studio?");
  await page.getByRole("button", { name: "Send" }).click();
  await expect(
    page.getByText("AI Marketing Studio", { exact: true }).last(),
  ).toBeVisible();

  await page.unrouteAll({ behavior: "wait" });
  await page.route("**/api/v1/assistant/ask", (route) => route.abort());
  await page
    .getByLabel("Ask a question about the portfolio")
    .fill("Is the assistant available?");
  await page.getByRole("button", { name: "Send" }).click();
  await expect(page.getByRole("alert")).toContainText(
    "The assistant is unavailable right now",
  );
});

test("public pages have no WCAG 2.2 A/AA accessibility violations", async ({
  page,
}) => {
  const routes = [
    "/",
    "/about",
    "/projects",
    "/projects/ai-marketing-studio",
    "/projects/pelukita",
    "/expertise",
    "/education",
    "/ai-assistant",
    "/contact",
    "/resume",
  ];

  for (const route of routes) {
    await page.goto(route);
    const results = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
      .analyze();

    expect(results.violations, `Accessibility violations on ${route}`).toEqual([]);
  }
});
