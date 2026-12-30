import AxeBuilder from "@axe-core/playwright";
import { expect, type Page, test } from "@playwright/test";
// Answers of our own API to the city's saved replies. tests/test_lots.py keeps them up to date.
import city from "./city.json" with { type: "json" };

type Reply = { status?: number; json?: unknown; wait?: Promise<void> };

/** Answers for the API, so that these tests never need the live city service. */
async function answer(page: Page, path: "addresses" | "lot", ...replies: Reply[]) {
  const asked: unknown[] = [];
  await page.route(`**/api/${path}`, async (route) => {
    asked.push(route.request().postDataJSON());
    const { wait, status = 200, json } = replies.length > 1 ? replies.shift()! : replies[0];
    await wait;
    await route.fulfill({ status, json }).catch(() => {}); // the page may have cancelled
  });
  return asked;
}

async function search(page: Page, text: string) {
  await page.goto("/lots");
  await page.getByLabel("Street address in Seattle").fill(text);
  await page.keyboard.press("Enter");
}

async function expectAccessible(page: Page) {
  const { violations } = await new AxeBuilder({ page }).analyze();
  expect(violations.map(({ id, nodes }) => [id, nodes.map((node) => node.html)])).toEqual([]);
  const extra = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(extra).toBe(0);
}

const results = (page: Page) => page.getByRole("region", { name: "Results" });
const map = (page: Page) => page.getByRole("img", { name: /^Outline of lot/ });

test("an address is picked from a list, and its lot is drawn", async ({ page }) => {
  await answer(page, "addresses", { json: city.one });
  const asked = await answer(page, "lot", { json: city.library });
  await search(page, "5614 22nd Ave NW apt 2");

  await expect(results(page)).toBeFocused();
  await expect(results(page)).toContainText("The search left out “APT 2”");
  await expect(map(page)).toBeHidden(); // nothing is picked for the user
  expect(asked).toEqual([]);
  await expectAccessible(page);

  await page.getByRole("button", { name: /5614 22ND AVE NW, Seattle 98107/ }).click();
  await expect(page.getByRole("heading", { name: "5614 22ND AVE NW" })).toBeVisible();
  expect(asked).toEqual([{ address_id: 601574 }]);
  await expect(map(page)).toHaveAccessibleName(/lot 2767700235 at 5614 22ND AVE NW/);
  await expect(results(page)).toContainText("28,490 sq ft");
  await expect(results(page)).toContainText("The two areas can differ.");
  await expect(results(page)).toContainText("City of Seattle, Office of Planning");
  await expect(results(page)).toContainText("Data provided by permission of King County");
  await expect(results(page)).toContainText("not a survey or a legal boundary");
  await expect(results(page)).toContainText("does not show where you may build");
  await expect(results(page)).not.toContainText(/approved|compliant|buildable|passes/i);
  await expectAccessible(page);

  // The whole lot is inside the drawing, and the drawing is on the screen.
  const drawing = (await map(page).boundingBox())!;
  const lot = (await page.locator(".found-lot").boundingBox())!;
  expect(drawing.width).toBeGreaterThan(200);
  expect(lot.x).toBeGreaterThan(drawing.x);
  expect(lot.x + lot.width).toBeLessThan(drawing.x + drawing.width);
  expect(lot.y).toBeGreaterThan(drawing.y);
  expect(lot.y + lot.height).toBeLessThan(drawing.y + drawing.height);
});

test("similar addresses are marked as similar", async ({ page }) => {
  await answer(page, "addresses", { json: city.matches });
  await search(page, "1000 4th");
  const picks = results(page).getByRole("button");
  await expect(picks).toHaveCount(2);
  for (const pick of await picks.all()) await expect(pick).toContainText("Similar to what you typed");
});

test("an irregular lot is drawn, and a different city outline is pointed out", async ({ page }) => {
  await answer(page, "addresses", { json: city.one });
  await answer(page, "lot", { json: city.irregular });
  await search(page, "1431 NE Boat St");
  await results(page).getByRole("button").click();
  await expect(map(page)).toBeVisible();
  const corners = (await page.locator(".found-lot").getAttribute("d"))!.split("L").length;
  expect(corners).toBeGreaterThan(40);
  await expect(results(page)).toContainText("draws a different outline");
});

test("an outline that the county has changed comes with a warning above the map", async ({ page }) => {
  await answer(page, "addresses", { json: city.one });
  const lot = (same_as_county: boolean | null) => ({
    json: { ...city.library, lot: { ...city.library.lot, same_as_county } },
  });
  await answer(page, "lot", lot(false), lot(null), lot(true));
  await search(page, "5614 22nd Ave NW");
  const show = () => page.getByRole("button", { name: /5614 22ND AVE NW/ }).click();
  const back = () => page.getByRole("button", { name: "Pick another address" }).click();
  const warning = page.getByText("This outline may be out of date.");
  const unknown = page.getByText("could not compare this outline");

  await show();
  await expect(warning).toBeVisible();
  expect((await warning.boundingBox())!.y).toBeLessThan((await map(page).boundingBox())!.y);
  await expect(page.getByRole("link", { name: "county's Parcel Viewer" })).toBeVisible();
  await expect(unknown).toBeHidden();
  await expectAccessible(page);

  await back();
  await show();
  await expect(unknown).toBeVisible();
  await expect(warning).toBeHidden();

  await back();
  await show();
  await expect(map(page)).toBeVisible();
  await expect(unknown).toBeHidden();
  await expect(warning).toBeHidden();
});

test("an address on two lots asks which one", async ({ page }) => {
  await answer(page, "addresses", { json: city.one });
  const choices = [
    { pin: "0000000001", listed_as: "1 TEST ST" },
    { pin: "0000000002", listed_as: null },
  ];
  const asked = await answer(page, "lot", { json: { lot: null, choices } }, { json: city.library });
  await search(page, "5614 22nd Ave NW");
  await results(page).getByRole("button").click();
  await expect(page.getByRole("heading", { name: "This address is on 2 lots" })).toBeVisible();
  await expect(map(page)).toBeHidden();
  await expectAccessible(page);
  await page.getByRole("button", { name: /Lot 0000000002/ }).click();
  await expect(map(page)).toBeVisible();
  expect(asked[1]).toEqual({ address_id: 601574, pin: "0000000002" });
});

test("no match, no lot and an outage each say what happened", async ({ page }) => {
  await answer(
    page,
    "addresses",
    { json: { ...city.one, matches: [] } },
    { status: 503, json: { detail: "The city's map service is not working right now." } },
    { json: city.one },
  );
  await answer(page, "lot", { status: 404, json: city.outside });
  await search(page, "1 Nowhere St");
  await expect(page.getByRole("heading", { name: "No address found" })).toBeVisible();
  await expect(results(page)).toContainText("Check the number and the street name");

  const alert = page.locator("#address-error");
  await page.getByRole("button", { name: "Search" }).click();
  await expect(alert).toContainText("not working right now");
  await expectAccessible(page);

  await page.getByRole("button", { name: "Search" }).click();
  await results(page).getByRole("button").click();
  await expect(alert).toContainText("outside Seattle's city limits");
  await expect(map(page)).toBeHidden();
  await expect(results(page).getByRole("button")).toBeEnabled(); // another one can be picked
});

test("a slow search says so, and can be cancelled", async ({ page }) => {
  let finish = () => {};
  const wait = new Promise<void>((resolve) => {
    finish = resolve;
  });
  await answer(page, "addresses", { json: city.one, wait });
  await search(page, "5614 22nd Ave NW");
  await expect(page.getByText("Searching the city's address list…")).toBeVisible();
  await expect(page.getByText("The city's service is slow right now")).toBeVisible();
  await page.getByRole("button", { name: "Cancel" }).click();
  await expect(page.getByLabel("Street address in Seattle")).toBeFocused();
  finish();
  await expect(page.getByRole("button", { name: "Search" })).toBeEnabled();
  await expect(results(page)).toBeEmpty();
});
