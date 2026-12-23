import type { Result } from "../api";
import type { Building, Design } from "./design";

type Point = [number, number, number];

const HOUSE_ROOF_RISE = 6; // the rules do not use the house's height, so it is a sketch

/** The same drawing in three dimensions, seen from above the street. */
export function MassingView({ design, height }: { design: Design; height?: Result }) {
  const { lotWidth, lotDepth, house, cottage } = design;
  const limit = height?.limit ?? design.height;
  const tooTall = height?.status === "problem found";
  const houseHeight =
    house.floors * 9.5 + (Math.min(house.width, house.depth) / 2) * (HOUSE_ROOF_RISE / 12);

  const buildings = [
    { name: "house", building: house, height: houseHeight, rise: HOUSE_ROOF_RISE },
    { name: "cottage", building: cottage, height: design.height, rise: design.roofRise },
    // Draw the farthest first, so nearer buildings cover it.
  ].sort((a, b) => nearness(a.building) - nearness(b.building));

  const tallest = Math.max(design.height, houseHeight, limit);
  const right = (lotWidth + lotDepth) * COS;
  const above = lotDepth * SIN + tallest;
  const below = lotWidth * SIN;
  const text = right / 34;
  const { x, y, width, depth } = cottage;
  const corner = project([x + width, y + depth, limit]);

  return (
    <svg
      className="massing"
      viewBox={`${-4} ${-above - 4} ${right + 8} ${above + below + 12}`}
      style={{ fontSize: text }}
      role="img"
      aria-label={`Three-dimensional view. The cottage is ${design.height} feet tall and the limit is ${limit} feet.`}
    >
      <polygon
        points={points([0, 0, 0], [lotWidth, 0, 0], [lotWidth, lotDepth, 0], [0, lotDepth, 0])}
        className="lot-ground"
      />
      <polygon
        points={points([0, 0, 0], [lotWidth, 0, 0], [lotWidth, lotDepth, 0], [0, lotDepth, 0])}
        className="lot-line"
      />
      {buildings.map(({ name, building, height, rise }) => (
        <Block
          key={name}
          name={name}
          building={building}
          height={height}
          rise={rise}
          broken={name === "cottage" && tooTall}
        />
      ))}
      <g className="height-limit" data-broken={tooTall}>
        <polygon
          points={points(
            [x, y, limit],
            [x + width, y, limit],
            [x + width, y + depth, limit],
            [x, y + depth, limit],
          )}
        />
        <path
          d={`M${project([x + width, y + depth, 0])}L${project([x + width, y + depth, limit])}`}
        />
        <text x={corner[0] + 1.5} y={corner[1]}>
          Limit {limit} ft
        </text>
      </g>
    </svg>
  );
}

const COS = Math.cos(Math.PI / 6);
const SIN = 0.5;

/** The street edge is at the lower left, and the lot runs back to the upper right. */
function project([x, y, z]: Point): [number, number] {
  return [(x + y) * COS, (x - y) * SIN - z];
}

const points = (...corners: Point[]) => corners.map((corner) => project(corner).join()).join(" ");

const nearness = ({ x, y, width, depth }: Building) => x + width / 2 - (y + depth / 2);

function Block({
  name,
  building: { x, y, width, depth },
  height,
  rise,
  broken,
}: {
  name: string;
  building: Building;
  height: number;
  rise: number;
  broken: boolean;
}) {
  const [x2, y2] = [x + width, y + depth];
  const alongLot = depth >= width; // the ridge follows the longer side
  const roof = Math.min((Math.min(width, depth) / 2) * (rise / 12), height - 7);
  const wall = height - Math.max(roof, 0);
  const middle: [number, number] = [x + width / 2, y + depth / 2];

  return (
    <g className={`block ${name}`} data-broken={broken}>
      {alongLot ? (
        <>
          <polygon
            className="roof far"
            points={points(
              [x, y, wall],
              [middle[0], y, height],
              [middle[0], y2, height],
              [x, y2, wall],
            )}
          />
          <polygon
            className="wall front"
            points={points(
              [x, y, 0],
              [x2, y, 0],
              [x2, y, wall],
              [middle[0], y, height],
              [x, y, wall],
            )}
          />
          <polygon
            className="wall side"
            points={points([x2, y, 0], [x2, y2, 0], [x2, y2, wall], [x2, y, wall])}
          />
          <polygon
            className="roof near"
            points={points(
              [x2, y, wall],
              [middle[0], y, height],
              [middle[0], y2, height],
              [x2, y2, wall],
            )}
          />
        </>
      ) : (
        <>
          <polygon
            className="roof far"
            points={points(
              [x, y2, wall],
              [x, middle[1], height],
              [x2, middle[1], height],
              [x2, y2, wall],
            )}
          />
          <polygon
            className="wall front"
            points={points([x, y, 0], [x2, y, 0], [x2, y, wall], [x, y, wall])}
          />
          <polygon
            className="wall side"
            points={points(
              [x2, y, 0],
              [x2, y2, 0],
              [x2, y2, wall],
              [x2, middle[1], height],
              [x2, y, wall],
            )}
          />
          <polygon
            className="roof near"
            points={points(
              [x, y, wall],
              [x, middle[1], height],
              [x2, middle[1], height],
              [x2, y, wall],
            )}
          />
        </>
      )}
    </g>
  );
}
