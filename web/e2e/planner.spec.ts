import { expect, type Page, test } from "@playwright/test";

const verdict = (page: Page) => page.locator(".verdict h2");
const rule = (page: Page, name: string) => page.locator(".rules li").filter({ hasText: name });

test.beforeEach(async ({ page }) => {
  await page.goto("/");
});

test("the example breaks two rules, and one click fixes them", async ({ page }) => {
  await expect(verdict(page)).toHaveText("Breaks 2 rules");
  await page.getByRole("button", { name: "Fix 2 problems for me" }).click();
  await expect(verdict(page)).toHaveText("More information needed");
  await page.getByRole("button", { name: "Answer this" }).click();
  await page.getByLabel("None of these apply").check();
  await expect(verdict(page)).toHaveText("Passes all ten checks");
  await page.getByRole("button", { name: "Start again" }).click();
  await expect(verdict(page)).toHaveText("Breaks 2 rules");
});

test("dragging the cottage to the side line breaks the side setback", async ({ page }) => {
  await expect(rule(page, "Side setback")).toHaveAttribute("data-status", "pass");
  const cottage = page.getByRole("button", { name: /^Cottage/ });
  await cottage.scrollIntoViewIfNeeded();
  const box = (await cottage.boundingBox())!;
  const [x, y] = [box.x + box.width / 2, box.y + box.height / 4];
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.mouse.move(x - 100, y, { steps: 5 });
  await page.mouse.up();
  await expect(rule(page, "Side setback")).toHaveAttribute("data-status", "problem found");
});

test("arrow keys move the cottage", async ({ page }) => {
  await page.getByRole("button", { name: /^Cottage/ }).focus();
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("ArrowDown");
  await expect(rule(page, "Rear setback")).toHaveAttribute("data-status", "pass");
});

test("typed sizes are checked, and special situations go to a person", async ({ page }) => {
  await page.getByRole("textbox", { name: "Height" }).fill("60");
  await expect(rule(page, "Height")).toHaveAttribute("data-status", "problem found");
  await page.locator("summary", { hasText: "Special situations" }).click();
  await page.getByLabel("The lot is in the shoreline district").check();
  await expect(verdict(page)).toHaveText("Needs a person to review");
});

for (const label of ["The lot touches Queen Anne Boulevard", "The lot is on a street corner"]) {
  test(`a person reviews it, and no limit is drawn: ${label}`, async ({ page }) => {
    await expect(page.locator(".zone")).toHaveCount(2);
    await page.getByRole("button", { name: "Fix 2 problems for me" }).click();
    await page.getByRole("button", { name: "Answer this" }).click();
    await expect(page.getByText("Zonara cannot find these for you")).toBeVisible();
    await page.getByLabel("None of these apply").check();
    await page.getByLabel(label).check();
    await expect(page.getByLabel("None of these apply")).not.toBeChecked();
    await expect(verdict(page)).toHaveText("Needs a person to review");
    await expect(page.locator(".rules li")).toHaveCount(0);
    await expect(page.locator(".zone")).toHaveCount(0);
    await page.getByLabel(label).uncheck();
    await expect(verdict(page)).toHaveText("More information needed");
  });
}

test("a failed check says so and can be repeated", async ({ page }) => {
  await page.route("**/api/check", (route) => route.abort());
  await page.getByRole("textbox", { name: "Bedrooms" }).fill("2");
  await expect(verdict(page)).toHaveText("Could not check this");
  await page.unroute("**/api/check");
  await page.getByRole("button", { name: "Check again" }).click();
  await expect(verdict(page)).toHaveText("Breaks 2 rules");
});
