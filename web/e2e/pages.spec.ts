import AxeBuilder from "@axe-core/playwright";
import { expect, type Page, test } from "@playwright/test";

async function check(page: Page) {
  const { violations } = await new AxeBuilder({ page }).analyze();
  expect(violations.map(({ id, nodes }) => [id, nodes.map((node) => node.html)])).toEqual([]);
  const overflow = () => document.documentElement.scrollWidth - window.innerWidth;
  expect(await page.evaluate(overflow)).toBeLessThanOrEqual(0);
}

test("the planner is accessible and fits the screen", async ({ page }) => {
  await page.goto("/");
  await page.locator("summary", { hasText: "Special situations" }).click();
  await check(page);
  await page.getByRole("button", { name: "3D" }).click();
  await check(page);
});

test("the form and report are accessible and fit the screen", async ({ page }) => {
  await page.goto("/numbers");
  await check(page);
  await page.getByRole("button", { name: "Fill in an example project" }).click();
  await page.getByRole("button", { name: "Check my project" }).click();
  await expect(page.getByRole("heading", { name: "Your zoning report" })).toBeVisible();
  await check(page);
});
