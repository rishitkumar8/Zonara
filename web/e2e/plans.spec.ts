import { execFileSync } from "node:child_process";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import AxeBuilder from "@axe-core/playwright";
import { expect, type Page, test } from "@playwright/test";

const folder = mkdtempSync(join(tmpdir(), "zonara-"));
test.beforeAll(() => {
  execFileSync("python3", ["scripts/make_test_pdfs.py", folder], { cwd: ".." });
});

async function upload(page: Page, name: string) {
  await page.goto("/plans");
  await page.getByLabel("Plan or application (PDF)").setInputFiles(join(folder, name));
}

const item = (page: Page, key: string) => page.locator(`#review-${key}`);

async function expectAccessible(page: Page) {
  const { violations } = await new AxeBuilder({ page }).analyze();
  expect(violations.map(({ id, nodes }) => [id, nodes.map((node) => node.html)])).toEqual([]);
  // Nothing may be wider than the screen.
  const extra = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(extra).toBe(0);
}

test("each number is shown with its words, page and picture", async ({ page }) => {
  await upload(page, "1-clear.pdf");
  await expect(page.getByRole("heading", { name: "Check what Zonara read" })).toBeVisible();
  await expect(page.getByText("These numbers are not verified")).toBeVisible();
  const height = item(page, "height_ft");
  await expect(height).toContainText("18.5 ft");
  await expect(height).toContainText("Page 1: DADU height: 18'-6\"");
  await expect(height.locator(".badge")).toHaveText("Found");
  const picture = height.getByRole("img");
  await expect(picture).toBeVisible();
  expect(await picture.evaluate((image: HTMLImageElement) => image.naturalWidth)).toBeGreaterThan(300);
  await expect(page.locator("main")).not.toContainText(/compliant|buildable|\d%/i);
  await expectAccessible(page);
});

test("a number can be corrected, and the original stays", async ({ page }) => {
  await upload(page, "3-wrong-height.pdf");
  const height = item(page, "height_ft");
  await expect(height.locator(".review-value")).toHaveText("17 ft");
  await expect(height.getByRole("listitem")).toHaveCount(1);
  await expect(height).toContainText("Page 1: Top of the little house: 17 ft");

  await height.getByRole("button", { name: /^Change/ }).click();
  await expect(height.getByRole("textbox")).toBeFocused();
  await height.getByRole("textbox").fill("tall");
  await page.keyboard.press("Enter");
  await expect(height.getByRole("alert")).toContainText("Enter a number");
  await expectAccessible(page);

  await height.getByRole("textbox").fill("216");
  await height.getByLabel("Unit").selectOption("in");
  await height.getByRole("button", { name: "Save" }).click();
  await expect(height.locator(".badge")).toHaveText("Changed by you");
  await expect(height.locator(".review-value")).toHaveText("18 ft");
  await expect(height.locator(".review-original")).toHaveText("Zonara read: 17 ft");
  await expect(height.getByRole("button", { name: /^Change/ })).toBeFocused();
  await expectAccessible(page);

  await height.getByRole("button", { name: "Undo my change" }).click();
  await expect(height.locator(".badge")).toHaveText("Found");
  await expect(height.locator(".review-value")).toHaveText("17 ft");

  await height.getByRole("button", { name: /^Change/ }).click();
  await height.getByRole("button", { name: "Leave this empty" }).click();
  await expect(height.locator(".badge")).toHaveText("Left empty by you");
  await expect(height.locator(".review-original")).toHaveText("Zonara read: 17 ft");
});

test("a height of the property next door is shown, and never chosen", async ({ page }) => {
  await upload(page, "12-next-door-only.pdf");
  const height = item(page, "height_ft");
  await expect(height.locator(".badge")).toHaveText("Not clear");
  await expect(height.locator(".review-value")).toHaveCount(0);
  await expect(height).toContainText("This may be about another building. Zonara did not choose.");
  await expect(height).toContainText("Cottage height on the property next door: 30 ft");
  await expect(height.getByRole("img")).toBeVisible();
  await expectAccessible(page);
  await page.getByLabel(/I compared these numbers/).check();
  await page.getByRole("button", { name: "Use these numbers" }).click();
  await expect(page.locator("#height_ft")).toHaveValue("");
});

test("different values are shown, and the user chooses", async ({ page }) => {
  await upload(page, "2-two-values.pdf");
  const rear = item(page, "rear_setback_ft");
  await expect(rear.locator(".badge")).toHaveText("Not clear");
  await expect(rear.locator(".evidence li")).toHaveCount(2);
  await expect(item(page, "cottage_sqft")).toContainText("The PDF gives a range");
  await expect(item(page, "front_setback_ft")).toContainText("About 58 ft");
  await expect(item(page, "bedrooms").locator(".badge")).toHaveText("Not found");
  await expectAccessible(page);
  await rear.getByRole("button", { name: "Use 7 ft" }).click();
  await expect(rear.locator(".review-value")).toHaveText("7 ft");
  await expect(rear.locator(".review-original")).toContainText("more than one possible value");
});

test("the reviewed numbers go to the check only after a confirmation", async ({ page }) => {
  await upload(page, "3-wrong-height.pdf");
  const height = item(page, "height_ft");
  await height.getByRole("button", { name: /^Change/ }).click();
  await height.getByRole("textbox").fill("18'-6\"");
  await height.getByRole("button", { name: "Save" }).click();
  await page.getByRole("button", { name: "Use these numbers" }).click();
  await expect(page.getByText("Tick the box above first.")).toBeVisible();
  await page.getByLabel(/I compared these numbers/).check();
  await page.getByRole("button", { name: "Use these numbers" }).click();

  await expect(page.locator("#height_ft")).toHaveValue("18.5");
  await expect(page.locator("#height_ft-note")).toHaveText(
    "Changed by you. Zonara read “17 ft” on page 1",
  );
  await expect(page.locator("#lot_sqft-note")).toContainText("From your PDF");
  await expect(page.getByLabel("None of these apply")).not.toBeChecked();
  await expectAccessible(page);
  await page.getByRole("button", { name: "Check my project" }).click();
  await expect(page.locator(".verdict h2")).toHaveText("More information needed");
});

test("scanned pages are named, and the other pages are still read", async ({ page }) => {
  await upload(page, "13-text-and-scans.pdf");
  const warning = page.locator("main").getByRole("alert").first();
  await expect(warning).toContainText("Zonara could not read pages 2 and 4.");
  await expect(page.getByRole("status")).toContainText("In 2 of 4 pages: 3 found");
  await expect(item(page, "lot_sqft").locator(".review-value")).toHaveText("5,000 sq ft");
  await expect(item(page, "height_ft").locator(".badge")).toHaveText("Not found");
  await expectAccessible(page);
});

test("a scan with only a page number is not called a plan with other words", async ({ page }) => {
  await upload(page, "14-scan-with-page-number.pdf");
  await expect(page.getByRole("heading", { name: "No numbers found in this PDF" })).toBeVisible();
  await expect(page.locator("main")).toContainText("Zonara could not read page 1. It looks like a scan");
  await expect(page.getByRole("status")).toContainText("no numbers in the text that it could read");
  await expect(page.locator("main")).not.toContainText("did not recognise the words");
});

test("letters that cannot be read are named, and the others are still read", async ({ page }) => {
  await upload(page, "15-some-letters-lost.pdf");
  const main = page.locator("main");
  await expect(main).toContainText("Zonara could not read page 2.");
  await expect(main).toContainText("Zonara could not read some letters on page 1.");
  await expect(item(page, "lot_sqft").locator(".review-value")).toHaveText("5,000 sq ft");
  await expectAccessible(page);
});

test("a plan with text on every page has no warning about scans", async ({ page }) => {
  await upload(page, "1-clear.pdf");
  await expect(page.getByRole("status")).toContainText("In 1 page: 16 found");
  await expect(page.locator("main")).not.toContainText("could not read");
});

test("a plan with other words gives empty fields, and no guesses", async ({ page }) => {
  await upload(page, "4-other-words.pdf");
  await expect(page.getByRole("heading", { name: "No numbers found in this PDF" })).toBeVisible();
  await item(page, "lot_sqft").getByRole("button", { name: "Type it in" }).click();
  await item(page, "lot_sqft").getByRole("textbox").fill("5,500");
  await item(page, "lot_sqft").getByRole("button", { name: "Save" }).click();
  await expect(item(page, "lot_sqft").locator(".review-original")).toHaveText(
    "Zonara read: nothing",
  );
});

for (const [name, message] of [
  ["5-scan.pdf", "It may be a scan"],
  ["16-all-letters-lost.pdf", "It may be a scan"],
  ["6-empty.pdf", "This file is empty"],
  ["7-fake.pdf", "This file is not a PDF"],
  ["9-password-is-test.pdf", "needs a password"],
  ["10-damaged.pdf", "damaged"],
  ["17-twenty-one-pages.pdf", "too many pages"],
  ["18-large-without-pictures.pdf", "larger than 4 MB, even without its pictures"],
]) {
  test(`${name} is refused with a reason, and another file can follow`, async ({ page }) => {
    await upload(page, name);
    await expect(page.getByRole("alert").filter({ hasText: message })).toBeVisible();
    await expectAccessible(page);
    await page.getByLabel("Plan or application (PDF)").setInputFiles(join(folder, "1-clear.pdf"));
    await expect(page.getByRole("heading", { name: "Check what Zonara read" })).toBeVisible();
  });
}

test("a large file loses its pictures in the browser, and is read as before", async ({ page }) => {
  let workers = 0;
  page.on("worker", () => workers++);
  await upload(page, "1-clear.pdf"); // small enough, so it is sent as it is
  await expect(page.getByRole("heading", { name: "Check what Zonara read" })).toBeVisible();
  expect(workers).toBe(0);

  const sent = page.waitForRequest("**/api/plan");
  await upload(page, "19-large-pictures.pdf");
  await expect(page.getByRole("heading", { name: "Check what Zonara read" })).toBeVisible();
  expect(workers).toBe(1);
  expect(Number((await (await sent).allHeaders())["content-length"])).toBeLessThan(100_000);
  await expect(page.locator(".badge", { hasText: /^Found$/ })).toHaveCount(16);
  await expect(item(page, "height_ft")).toContainText("Page 1: DADU height: 18'-6\"");
  await expect(item(page, "height_ft").getByRole("img")).toBeVisible();
  // The scan is still recognised, although its picture was not sent.
  await expect(page.getByText("could not read page 2")).toBeVisible();
  await expectAccessible(page);
});

for (const name of ["8-huge.pdf", "11-eleven-pages.pdf"]) {
  test(`${name} is read, because it is small enough or can be made so`, async ({ page }) => {
    await upload(page, name);
    await expect(page.getByRole("heading", { name: "Check what Zonara read" })).toBeVisible();
    await expect(item(page, "height_ft")).toContainText("18.5 ft");
  });
}

test("a server error gives a safe message, and waiting can be cancelled", async ({ page }) => {
  await page.route("**/api/plan", (route) =>
    route.fulfill({ status: 500, json: { detail: "Traceback in /srv/app" } }),
  );
  await upload(page, "1-clear.pdf");
  await expect(page.getByText("The PDF could not be read.")).toBeVisible();
  await expect(page.locator("body")).not.toContainText("Traceback");

  await page.unroute("**/api/plan");
  await page.route("**/api/plan", () => {}); // never answers
  await page.getByLabel("Plan or application (PDF)").setInputFiles(join(folder, "1-clear.pdf"));
  await expect(page.getByText("Reading your PDF…")).toBeVisible();
  await page.getByRole("button", { name: "Cancel" }).click();
  await expect(page.getByLabel("Plan or application (PDF)")).toBeEnabled();
});
