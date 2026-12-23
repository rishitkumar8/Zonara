import { expect, test } from "@playwright/test";

test("an example project gives a report that can be corrected", async ({ page }) => {
  await page.goto("/numbers");
  await page.getByRole("button", { name: "Fill in an example project" }).click();
  await page.getByRole("button", { name: "Check my project" }).click();
  await expect(page.locator(".verdict h2")).toHaveText("Breaks 2 rules");
  await expect(page.locator(".rules li")).toHaveCount(10);

  await page.getByRole("button", { name: "Change my numbers" }).click();
  await page.locator("#covered_sqft").fill("2,400");
  await page.locator("#rear_setback_ft").fill("5");
  await page.getByRole("button", { name: "Check my project" }).click();
  await expect(page.locator(".verdict h2")).toHaveText("Passes all ten checks");
});

test("empty and wrong numbers are never guessed", async ({ page }) => {
  await page.goto("/numbers");
  await page.getByRole("button", { name: "Check my project" }).click();
  await expect(page.locator(".verdict h2")).toHaveText("More information needed");

  await page.getByRole("button", { name: "Change my numbers" }).click();
  await page.locator("#lot_sqft").fill("big");
  await page.getByRole("button", { name: "Check my project" }).click();
  await expect(page.locator("#lot_sqft")).toBeFocused();
  await expect(page.getByText("Enter a number, such as 5.5.")).toBeVisible();
});
