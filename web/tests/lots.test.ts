import assert from "node:assert/strict";
import { afterEach, test } from "node:test";
import { findLot, NO_ANSWER, scaleLength, toPath, whyNothing } from "../app/lots/lots.ts";

const realFetch = globalThis.fetch;
afterEach(() => {
  globalThis.fetch = realFetch;
});

const never = new AbortController().signal;

test("a part with a hole and a second part become one path, with north up", () => {
  const path = toPath(
    [
      [
        [[0, 0], [0, 10], [10, 10], [0, 0]],
        [[1, 1], [2, 1], [2, 2], [1, 1]],
      ],
      [[[20, 0], [20, 5], [25, 5], [20, 0]]],
    ],
    10,
  );
  assert.equal(path, "M0 10L0 0L10 0L0 10ZM1 9L2 9L2 8L1 9ZM20 10L20 5L25 5L20 10Z");
});

test("the scale bar is a round number and fits", () => {
  for (const [width, feet] of [[160, 20], [266.5, 50], [455, 100], [1900, 200], [11292, 2000]]) {
    assert.equal(scaleLength(width), feet);
  }
});

test("an empty list says why", () => {
  const empty = { searched: "", left_out: null, matches: [], more: false };
  assert.match(whyNothing({ ...empty, outside: true, not_in_use: false }), /outside Seattle/);
  assert.match(whyNothing({ ...empty, outside: false, not_in_use: true }), /no longer in use/);
  assert.match(whyNothing({ ...empty, outside: false, not_in_use: false }), /Check the number/);
});

test("the API's message is shown, and nothing else from a broken reply", async () => {
  const replies: [Response, string][] = [
    [Response.json({ detail: "The city is slow." }, { status: 504 }), "The city is slow."],
    [Response.json({ detail: [{ type: "missing" }] }, { status: 422 }), NO_ANSWER],
    [new Response("<h1>Stack trace</h1>", { status: 500 }), NO_ANSWER],
  ];
  for (const [reply, error] of replies) {
    globalThis.fetch = async () => reply;
    assert.deepEqual(await findLot(1, undefined, never), { error });
  }
});
