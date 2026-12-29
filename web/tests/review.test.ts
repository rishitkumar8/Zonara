import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { afterEach, test } from "node:test";
import type { Field } from "../app/api.ts";
import {
  answersFrom,
  choose,
  correct,
  type FoundField,
  type Mention,
  nameOf,
  partlyReadPages,
  type PlanReading,
  problemWith,
  readPlan,
  showFound,
  sourceNote,
  stateOf,
  tidy,
  unreadPages,
} from "../app/plans/review.ts";

const groups = JSON.parse(readFileSync(new URL("../app/fields.json", import.meta.url), "utf8"));
const fields: Field[] = groups.flatMap((group: { fields: Field[] }) => group.fields);
const field = (key: string) => fields.find((one) => one.key === key) as Field;
const date: Field = { key: "application_date", label: "Date" };

const mention = (text: string, value: Mention["value"], page = 1): Mention => ({
  text, value, page, low: null, high: null, could_be: [],
});
const stated = (one: Mention): FoundField => ({
  status: "found",
  reading: { state: "stated", value: one.value, low: null, high: null, mentions: [one] },
  snippets: [one.text ?? ""],
  reason: null,
});
const absent: FoundField = {
  status: "not found",
  reading: { state: "absent", value: null, low: null, high: null, mentions: [] },
  snippets: [],
  reason: null,
};
const unclear: FoundField = {
  status: "ambiguous",
  reading: {
    state: "conflicting", value: null, low: null, high: null,
    mentions: [mention("5 ft", 5), mention("7 ft", 7)],
  },
  snippets: ["5 ft", "7 ft"],
  reason: "The document gives different values.",
};
const plan: PlanReading = {
  prediction: {
    reader: "test",
    pages: 1,
    fields: {
      height_ft: stated(mention("17'-4\"", 17 + 4 / 12, 2)),
      rear_setback_ft: unclear,
      bedrooms: absent,
      rear_on_alley: stated(mention("No", false)),
    },
    special_cases: { status: "found", value: [], mentions: [] },
  },
  pictures: {},
};

function saved(key: string, text: string, unit?: string) {
  const result = correct(field(key) ?? date, text, unit);
  assert.ok("correction" in result && result.correction !== "absent", JSON.stringify(result));
  return result.correction.value;
}

test("a correction can use other units", () => {
  assert.equal(saved("lot_sqft", "5,000", "sq ft"), "5000");
  assert.equal(saved("lot_sqft", "0.1", "acres"), "4356");
  assert.equal(saved("height_ft", "18.5", "ft"), "18.5");
  assert.equal(saved("height_ft", "222", "in"), "18.5");
  assert.equal(saved("height_ft", "18'-6\"", "ft"), "18.5");
  assert.equal(saved("height_ft", "17' 4\"", "ft"), "17.3333");
  assert.equal(saved("rear_setback_ft", "0", "ft"), "0");
  assert.equal(saved("bedrooms", "0"), "0");
  assert.equal(saved("rear_on_alley", "yes"), "yes");
  assert.equal(saved("application_date", "2026-02-28"), "2026-02-28");
});

for (const [key, text] of [
  ["lot_sqft", ""], ["lot_sqft", "big"], ["lot_sqft", "0"], ["lot_sqft", "-5"],
  ["lot_sqft", "1e9"], ["lot_sqft", "999999999"], ["lot_sqft", "5,00"], ["lot_sqft", "."],
  ["height_ft", "18'-14\""], ["height_ft", "18 sq ft"], ["bedrooms", "1.5"], ["main_homes", "0"],
  ["adus", "101"], ["rear_on_alley", ""], ["application_date", "2026-02-30"],
]) {
  test(`${key} cannot be “${text}”`, () => {
    assert.ok("error" in correct(field(key) ?? date, text));
  });
}

test("the pages that could not be read are named", () => {
  assert.deepEqual(unreadPages(plan), []); // an older API does not send the pages
  assert.deepEqual(unreadPages({ ...plan, pages: ["read", "blank"] }), []);
  assert.deepEqual(unreadPages({ ...plan, pages: ["read", "no_text", "blank", "little_text"] }), [2, 4]);
  assert.equal(nameOf([2]), "page 2");
  assert.equal(nameOf([2, 4]), "pages 2 and 4");
  assert.equal(nameOf([1, 2, 10]), "pages 1, 2 and 10");
});

test("a page with some unreadable letters has its own warning", () => {
  const pages: PlanReading["pages"] = ["read", "some_letters", "no_text", "some_letters"];
  assert.deepEqual(partlyReadPages({ ...plan, pages }), [2, 4]);
  assert.deepEqual(unreadPages({ ...plan, pages }), [3]);
  assert.deepEqual(partlyReadPages(plan), []);
});

test("a correction never changes what was read", () => {
  const before = structuredClone(plan);
  const corrections = { height_ft: { value: "20", typed: "20 ft" }, bedrooms: "absent" } as const;
  assert.equal(answersFrom(plan, corrections).values.height_ft, "20");
  assert.deepEqual(plan, before);
  assert.equal(showFound(plan.prediction.fields.height_ft, field("height_ft")), "17.33 ft");
  assert.match(sourceNote("height_ft", "20", plan, corrections), /^Changed by you.*17'-4".*page 2/);
  assert.match(sourceNote("height_ft", "17.3333", plan, {}), /^From your PDF/);
});

test("an unclear value stays empty until the user chooses", () => {
  assert.equal(answersFrom(plan, {}).values.rear_setback_ft, "");
  const chosen = { rear_setback_ft: choose(mention("7 ft", 7)) };
  assert.equal(answersFrom(plan, chosen).values.rear_setback_ft, "7");
  assert.match(sourceNote("rear_setback_ft", "7", plan, chosen), /^Chosen by you/);
});

test("special situations are never answered for the user", () => {
  assert.equal(answersFrom(plan, {}).noSpecialCases, false);
});

test("each state has its own name", () => {
  const { height_ft, rear_setback_ft, bedrooms } = plan.prediction.fields;
  assert.equal(stateOf(height_ft), "found");
  assert.equal(stateOf(rear_setback_ft), "unclear");
  assert.equal(stateOf(bedrooms), "missing");
  assert.equal(stateOf(height_ft, "absent"), "absent");
  assert.equal(stateOf(height_ft, { value: "1", typed: "1" }), "changed");
  const about = structuredClone(height_ft);
  about.reading!.state = "approximate";
  assert.equal(stateOf(about), "check");
});

test("the line around a value is easy to read", () => {
  assert.equal(tidy("Lot size | 5,000 SF"), "Lot size: 5,000 SF");
  assert.equal(tidy("Height .............. 17 ft"), "Height … 17 ft");
});

// Uploading

const realFetch = globalThis.fetch;
afterEach(() => {
  globalThis.fetch = realFetch;
});
const pdf = new File(["%PDF-1.7 test"], "my-address.pdf");

function reply(status: number, body: string) {
  globalThis.fetch = async () => new Response(body, { status });
}

test("bad files are stopped before they are sent", async () => {
  assert.match((await problemWith(new File([], "a.pdf"))) ?? "", /empty/);
  assert.match((await problemWith(new File(["hello"], "a.pdf"))) ?? "", /not a PDF/);
  const huge = new File(["%PDF-", new Uint8Array(50 * 1024 ** 2)], "a.pdf");
  assert.match((await problemWith(huge)) ?? "", /larger than 50 MB/);
  assert.equal(await problemWith(pdf), null);
});

test("a known problem is explained, and an unknown one says nothing about the server", async () => {
  reply(422, JSON.stringify({ detail: "This PDF needs a password.", problem: "password" }));
  assert.deepEqual(await readPlan(pdf), { error: "This PDF needs a password." });
  for (const [status, body] of [
    [500, JSON.stringify({ detail: "Traceback in /srv/app" })],
    [502, "<html>Bad gateway</html>"],
    [404, JSON.stringify({ detail: "Not Found" })],
  ] as const) {
    reply(status, body);
    const outcome = await readPlan(pdf);
    assert.ok("error" in outcome && /could not be read/.test(outcome.error));
  }
});

test("a lost connection and a slow answer give a message", async () => {
  globalThis.fetch = async () => {
    throw new TypeError("network");
  };
  assert.match(JSON.stringify(await readPlan(pdf)), /could not be read/);
  const timeout = AbortSignal.timeout;
  AbortSignal.timeout = () => {
    const late = new AbortController();
    setTimeout(() => late.abort(), 10);
    return late.signal;
  };
  globalThis.fetch = (_, options) =>
    new Promise((_, stop) => {
      options?.signal?.addEventListener("abort", () => stop(new Error("aborted")));
    });
  const outcome = await readPlan(pdf);
  AbortSignal.timeout = timeout;
  assert.match(JSON.stringify(outcome), /took too long/);
});

test("only a large file is made smaller, and only the smaller copy is sent", async () => {
  let sent: BodyInit | null | undefined;
  globalThis.fetch = async (_, options) => {
    sent = options?.body;
    return new Response("{}");
  };
  const unwanted = async () => assert.fail("a small file must stay as it is");
  await readPlan(pdf, undefined, unwanted);
  assert.equal(sent, pdf);

  const large = new File(["%PDF-", new Uint8Array(4 * 1024 ** 2)], "a.pdf");
  const copy = new Blob(["%PDF-1.7 smaller"]);
  assert.ok("plan" in (await readPlan(large, undefined, async () => copy)));
  assert.equal(sent, copy);

  sent = undefined;
  const error = async (smaller: Blob | null) =>
    JSON.stringify(await readPlan(large, undefined, async () => smaller));
  assert.match(await error(null), /could not make it smaller/);
  assert.match(await error(large), /even without its pictures/);
  assert.equal(sent, undefined);
});

test("the name of the file is not sent", async () => {
  let sent: RequestInit | undefined;
  globalThis.fetch = async (_, options) => {
    sent = options;
    return new Response("{}");
  };
  await readPlan(pdf);
  assert.ok(!JSON.stringify(sent?.headers).includes("my-address"));
});
