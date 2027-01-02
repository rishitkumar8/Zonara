/** The drawing: a lot, a house and a cottage. All sizes are in feet. */

export type Building = { x: number; y: number; width: number; depth: number; floors: number };
export type BuildingName = "house" | "cottage";

export type Design = {
  lotWidth: number;
  lotDepth: number;
  onAlley: boolean;
  otherCovered: number; // porches and sheds, in square feet
  attachedAdus: number;
  house: Building; // x is from the left lot line, y is from the street
  cottage: Building;
  bedrooms: number;
  height: number;
  roofRise: number; // for every 12 inches across
  specialCases: string[];
  noSpecialCases: boolean; // the user said that none apply
};

/** The starting example. It breaks two rules on purpose. */
export const SAMPLE: Design = {
  lotWidth: 50,
  lotDepth: 100,
  onAlley: false,
  otherCovered: 180,
  attachedAdus: 0,
  house: { x: 7, y: 15, width: 36, depth: 44, floors: 2 },
  cottage: { x: 6, y: 67, width: 26, depth: 30, floors: 1 },
  bedrooms: 1,
  height: 18,
  roofRise: 5,
  specialCases: [],
  noSpecialCases: false,
};

export const SNAP = 0.5;
const SMALLEST = 8;

export const snap = (value: number) => Math.round(value / SNAP) * SNAP;
const clamp = (value: number, low: number, high: number) => Math.min(Math.max(value, low), high);
const area = (building: Building) => building.width * building.depth;

/** Keep both buildings on the lot. */
export function fitToLot(design: Design): Design {
  const fit = (building: Building): Building => {
    const width = clamp(building.width, SMALLEST, design.lotWidth);
    const depth = clamp(building.depth, SMALLEST, design.lotDepth);
    return {
      ...building,
      width,
      depth,
      x: clamp(building.x, 0, design.lotWidth - width),
      y: clamp(building.y, 0, design.lotDepth - depth),
    };
  };
  return { ...design, house: fit(design.house), cottage: fit(design.cottage) };
}

/** The distances that the rules use, measured between walls. */
export function measure({ lotWidth, lotDepth, house, cottage }: Design) {
  const left = cottage.x;
  const right = lotWidth - cottage.x - cottage.width;
  const gapAcross = Math.max(
    house.x - cottage.x - cottage.width,
    cottage.x - house.x - house.width,
    0,
  );
  const gapAlong = Math.max(
    house.y - cottage.y - cottage.depth,
    cottage.y - house.y - house.depth,
    0,
  );
  return {
    front: cottage.y,
    rear: lotDepth - cottage.y - cottage.depth,
    side: Math.min(left, right),
    nearestSide: left <= right ? ("left" as const) : ("right" as const),
    gap: Math.hypot(gapAcross, gapAlong),
  };
}

/** Turn the drawing into the facts that the checks need. */
export function toProject(design: Design) {
  const { front, rear, side, gap } = measure(design);
  const cottageFloor = area(design.cottage) * design.cottage.floors;
  return {
    special_cases: design.specialCases,
    lot_sqft: design.lotWidth * design.lotDepth,
    main_homes: 1,
    adus: 1 + design.attachedAdus,
    bedrooms: design.bedrooms,
    cottage_sqft: cottageFloor,
    total_floor_sqft: area(design.house) * design.house.floors + cottageFloor,
    covered_sqft: area(design.house) + area(design.cottage) + design.otherCovered,
    height_ft: design.height,
    roof_rise_per_12: design.roofRise,
    front_setback_ft: front,
    side_setback_average_ft: side, // straight walls, so the average is also the narrowest
    side_setback_narrowest_ft: side,
    rear_setback_ft: rear,
    rear_on_alley: design.onAlley,
    building_gap_ft: Math.floor(gap * 100) / 100, // never round a gap up to the limit
  };
}

type Problem = { rule_id: string; actual: number | null; limit: number | null };

/** Change the drawing just enough to pass one rule. Other rules are checked again afterwards. */
export function applyFix(design: Design, { rule_id, actual, limit }: Problem): Design {
  if (actual === null || limit === null) return design;
  const { house, cottage } = design;
  const change = (next: Partial<Building>) =>
    fitToLot({ ...design, cottage: { ...cottage, ...next } });
  const shrinkFootprint = (excess: number) =>
    change({
      depth: Math.floor((area(cottage) - excess) / cottage.width / SNAP) * SNAP,
    });

  switch (rule_id) {
    case "front_setback":
      return change({ y: limit });
    case "rear_setback":
      return change({ y: design.lotDepth - cottage.depth - limit });
    case "side_setback":
      return change({
        x: measure(design).nearestSide === "left" ? limit : design.lotWidth - cottage.width - limit,
      });
    case "building_gap":
      return change({
        y:
          cottage.y + cottage.depth / 2 > house.y + house.depth / 2
            ? house.y + house.depth + limit
            : house.y - cottage.depth - limit,
      });
    case "height":
      return { ...design, height: limit };
    case "adu_count":
      return { ...design, attachedAdus: limit - 1 };
    case "lot_coverage": {
      const excess = actual - limit;
      const fromOther = Math.min(design.otherCovered, Math.ceil(excess));
      if (fromOther >= excess) return { ...design, otherCovered: design.otherCovered - fromOther };
      return { ...shrinkFootprint(excess - fromOther), otherCovered: 0 };
    }
    case "cottage_size":
    case "floor_area_ratio":
      return shrinkFootprint((actual - limit) / cottage.floors);
    default:
      return design;
  }
}

/** Rules that a button can fix. The others need a decision about the project itself. */
export const CAN_FIX = new Set([
  "front_setback",
  "rear_setback",
  "side_setback",
  "building_gap",
  "height",
  "adu_count",
  "lot_coverage",
  "cottage_size",
  "floor_area_ratio",
]);
