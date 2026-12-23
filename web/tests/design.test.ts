import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import {
  applyFix,
  type Design,
  fitToLot,
  measure,
  SAMPLE,
  toProject,
} from "../app/planner/design.ts";

const withCottage = (change: Partial<Design["cottage"]>): Design => ({
  ...SAMPLE,
  cottage: { ...SAMPLE.cottage, ...change },
});

test("the sample drawing gives the facts saved for the Python tests", () => {
  const saved = JSON.parse(readFileSync(new URL("./sample-project.json", import.meta.url), "utf8"));
  assert.deepEqual(toProject(SAMPLE), saved);
});

test("setbacks and the gap are measured from the walls", () => {
  assert.deepEqual(measure(SAMPLE), { front: 67, rear: 3, side: 6, nearestSide: "left", gap: 8 });
});

test("the gap is diagonal when the buildings share no wall line", () => {
  const design: Design = {
    ...SAMPLE,
    house: { x: 0, y: 0, width: 20, depth: 20, floors: 1 },
    cottage: { x: 23, y: 24, width: 10, depth: 10, floors: 1 },
  };
  assert.equal(measure(design).gap, 5);
  design.cottage.y = 10;
  assert.equal(measure(design).gap, 3);
  design.cottage.x = 15;
  assert.equal(measure(design).gap, 0);
});

test("a gap just under the limit is not rounded up to it", () => {
  const design: Design = {
    ...SAMPLE,
    house: { x: 0, y: 0, width: 20, depth: 20, floors: 1 },
    cottage: { x: 20.5, y: 24.9739, width: 10, depth: 10, floors: 1 },
  };
  assert.ok(toProject(design).building_gap_ft < 5);
});

test("buildings stay on the lot", () => {
  const { cottage } = fitToLot(withCottage({ x: 200, y: -10, width: 1 }));
  assert.deepEqual(cottage, { x: 42, y: 0, width: 8, depth: 30, floors: 1 });
});

test("each fix reaches the limit", () => {
  const rear = applyFix(SAMPLE, { rule_id: "rear_setback", actual: 3, limit: 5 });
  assert.equal(measure(rear).rear, 5);

  const side = applyFix(withCottage({ x: 21 }), { rule_id: "side_setback", actual: 3, limit: 5 });
  assert.equal(measure(side).side, 5);

  const gap = applyFix(withCottage({ y: 60 }), { rule_id: "building_gap", actual: 1, limit: 5 });
  assert.equal(measure(gap).gap, 5);

  const covered = applyFix(SAMPLE, { rule_id: "lot_coverage", actual: 2544, limit: 2500 });
  assert.equal(toProject(covered).covered_sqft, 2500);

  // Not enough porch to remove, so the cottage shrinks too.
  const smaller = applyFix(
    { ...SAMPLE, otherCovered: 10 },
    { rule_id: "lot_coverage", actual: 2374, limit: 2300 },
  );
  assert.ok(toProject(smaller).covered_sqft <= 2300);

  const size = applyFix(withCottage({ floors: 2 }), {
    rule_id: "cottage_size",
    actual: 1560,
    limit: 1000,
  });
  assert.ok(toProject(size).cottage_sqft <= 1000);
});
