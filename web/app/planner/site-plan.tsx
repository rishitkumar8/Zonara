import { type KeyboardEvent, type PointerEvent, useRef } from "react";
import type { Result } from "../api";
import { type BuildingName, type Design, fitToLot, measure, snap } from "./design";

type Props = {
  design: Design;
  results: Map<string, Result>;
  onChange: (design: Design) => void;
};

type Drag = {
  name: BuildingName;
  resize: boolean;
  startX: number;
  startY: number;
  from: Design;
};

const SIDE_ROOM = 20; // feet around the lot, for labels
const TOP_ROOM = 13;
const STREET = 16;

/** The lot from above, to scale. The street is at the bottom. */
export function SitePlan({ design, results, onChange }: Props) {
  const svg = useRef<SVGSVGElement>(null);
  const drag = useRef<Drag | null>(null);
  const { lotWidth, lotDepth, house, cottage } = design;
  const sizes = measure(design);

  const viewWidth = lotWidth + SIDE_ROOM * 2;
  const viewHeight = lotDepth + TOP_ROOM + STREET;
  const text = Math.max(viewWidth / 32, viewHeight / 42);
  // On screen, y grows downwards. In the design, it grows away from the street.
  const top = (building: { y: number; depth: number }) => lotDepth - building.y - building.depth;

  const broken = (...rules: string[]) =>
    rules.some((rule) => results.get(rule)?.status === "problem found");
  const limit = (rule: string) => results.get(rule)?.limit ?? 0;

  function toFeet(event: PointerEvent) {
    const point = new DOMPoint(event.clientX, event.clientY);
    return point.matrixTransform(svg.current!.getScreenCTM()!.inverse());
  }

  function start(event: PointerEvent<SVGElement>, name: BuildingName, resize = false) {
    if (event.button !== 0) return;
    event.stopPropagation();
    const { x, y } = toFeet(event);
    drag.current = { name, resize, startX: x, startY: y, from: design };
    event.currentTarget.setPointerCapture(event.pointerId);
  }

  function move(event: PointerEvent) {
    if (!drag.current) return;
    const { name, resize, startX, startY, from } = drag.current;
    const { x, y } = toFeet(event);
    const across = snap(x - startX);
    const up = snap(startY - y);
    const building = from[name];
    // The handle is at the corner nearest the street, so the far wall stays where it is.
    const farWall = building.y + building.depth;
    const depth = Math.min(Math.max(building.depth - up, 8), farWall);
    const next = resize
      ? {
          width: Math.min(building.width + across, from.lotWidth - building.x),
          depth,
          y: farWall - depth,
        }
      : { x: building.x + across, y: building.y + up };
    onChange(fitToLot({ ...from, [name]: { ...building, ...next } }));
  }

  function nudge(event: KeyboardEvent, name: BuildingName) {
    const step = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[
      event.key
    ];
    if (!step) return;
    event.preventDefault();
    const size = event.shiftKey ? 5 : 1;
    const building = design[name];
    onChange(
      fitToLot({
        ...design,
        [name]: { ...building, x: building.x + step[0] * size, y: building.y + step[1] * size },
      }),
    );
  }

  const handlers = {
    onPointerMove: move,
    onPointerUp: () => {
      drag.current = null;
    },
    onPointerCancel: () => {
      drag.current = null;
    },
  };

  const side = limit("side_setback");
  const zone = {
    x: side,
    y: limit("rear_setback"),
    width: Math.max(lotWidth - side * 2, 0),
    height: Math.max(lotDepth - limit("rear_setback") - limit("front_setback"), 0),
  };
  const gap = limit("building_gap");
  const behind = cottage.y >= house.y + house.depth;
  const inFront = cottage.y + cottage.depth <= house.y;
  const sideX = sizes.nearestSide === "left" ? 0 : lotWidth;
  const wallX = sizes.nearestSide === "left" ? cottage.x : cottage.x + cottage.width;
  const cottageMiddle = cottage.x + cottage.width / 2;
  const cottageBroken = broken(
    "front_setback",
    "rear_setback",
    "side_setback",
    "building_gap",
    "cottage_size",
    "height",
  );
  const porchDepth = design.otherCovered / house.width;

  return (
    <svg
      ref={svg}
      className="site-plan"
      viewBox={`${-SIDE_ROOM} ${-TOP_ROOM} ${viewWidth} ${viewHeight}`}
      style={{ fontSize: text }}
      role="group"
      aria-label={`Site plan. The lot is ${lotWidth} by ${lotDepth} feet.`}
    >
      <defs>
        <pattern id="keep-clear" width="2.4" height="2.4" patternUnits="userSpaceOnUse">
          <path d="M-0.6 0.6L0.6 -0.6M0 2.4L2.4 0M1.8 3L3 1.8" className="hatch" />
        </pattern>
      </defs>

      {design.onAlley ? (
        <g>
          <rect x={-SIDE_ROOM} y={-TOP_ROOM + 2} width={viewWidth} height={9} className="road" />
          <text x={lotWidth / 2} y={-TOP_ROOM + 6.5} className="place">
            Alley
          </text>
        </g>
      ) : (
        <text x={lotWidth / 2} y={-TOP_ROOM + 5} className="place">
          Neighbor behind
        </text>
      )}
      <rect
        x={-SIDE_ROOM}
        y={lotDepth + 5}
        width={viewWidth}
        height={STREET - 5}
        className="road"
      />
      <text x={lotWidth / 2} y={lotDepth + 5 + (STREET - 5) / 2} className="place">
        Street
      </text>

      <rect width={lotWidth} height={lotDepth} className="lot-ground" />
      {/* Without results there are no limits, so nothing may look allowed. */}
      {results.size > 0 && (
        <>
          <path
            fillRule="evenodd"
            fill="url(#keep-clear)"
            d={`M0 0H${lotWidth}V${lotDepth}H0ZM${zone.x} ${zone.y}h${zone.width}v${zone.height}h${-zone.width}Z`}
          />
          <rect {...zone} className="zone" />
          <rect
            x={Math.max(house.x - gap, 0)}
            y={Math.max(top(house) - gap, 0)}
            width={Math.min(house.x + house.width + gap, lotWidth) - Math.max(house.x - gap, 0)}
            height={Math.min(top(house) + house.depth + gap, lotDepth) - Math.max(top(house) - gap, 0)}
            className="zone"
          />
        </>
      )}
      <rect width={lotWidth} height={lotDepth} className="lot-line" />

      {porchDepth > 0 && porchDepth <= house.y && (
        <rect
          x={house.x}
          y={top(house) + house.depth}
          width={house.width}
          height={porchDepth}
          className="porch"
        />
      )}
      <g
        tabIndex={0}
        role="button"
        aria-label={`House ${house.width} × ${house.depth} ft. Use the arrow keys to move it.`}
        className="movable house"
        onPointerDown={(event) => start(event, "house")}
        onKeyDown={(event) => nudge(event, "house")}
        {...handlers}
      >
        <rect x={house.x} y={top(house)} width={house.width} height={house.depth} />
        <text x={house.x + house.width / 2} y={top(house) + house.depth / 2}>
          {"House "}
        </text>
        <text
          x={house.x + house.width / 2}
          y={top(house) + house.depth / 2 + text * 1.2}
          className="size"
        >
          {house.width} × {house.depth} ft
        </text>
      </g>

      <g
        tabIndex={0}
        role="button"
        aria-label={`Cottage ${cottage.width} × ${cottage.depth} ft. Use the arrow keys to move it.`}
        className="movable cottage"
        data-broken={cottageBroken}
        onPointerDown={(event) => start(event, "cottage")}
        onKeyDown={(event) => nudge(event, "cottage")}
        {...handlers}
      >
        <rect x={cottage.x} y={top(cottage)} width={cottage.width} height={cottage.depth} />
        <text x={cottageMiddle} y={top(cottage) + cottage.depth / 2 - text * 0.6}>
          {"Cottage "}
        </text>
        <text x={cottageMiddle} y={top(cottage) + cottage.depth / 2 + text * 0.6} className="size">
          {cottage.width} × {cottage.depth} ft
        </text>
      </g>
      <g className="resize" onPointerDown={(event) => start(event, "cottage", true)} {...handlers}>
        {/* The clear circle makes the handle easier to touch. */}
        <circle cx={cottage.x + cottage.width} cy={top(cottage) + cottage.depth} r={4.5} />
        <circle
          cx={cottage.x + cottage.width}
          cy={top(cottage) + cottage.depth}
          r={1.3}
          className="dot"
        />
      </g>

      <Dimension
        from={[cottageMiddle, 0]}
        to={[cottageMiddle, top(cottage)]}
        label={feet(sizes.rear)}
        labelAt={[lotWidth + 2, Math.max(top(cottage) / 2, 0)]}
        anchor="start"
        name="Rear"
        broken={broken("rear_setback")}
      />
      <Dimension
        from={[sideX, top(cottage) + cottage.depth / 2]}
        to={[wallX, top(cottage) + cottage.depth / 2]}
        label={feet(sizes.side)}
        labelAt={[sideX === 0 ? -2 : lotWidth + 2, top(cottage) + cottage.depth / 2]}
        anchor={sideX === 0 ? "end" : "start"}
        name="Side"
        broken={broken("side_setback")}
      />
      {(behind || inFront) && (
        <Dimension
          from={[cottageMiddle, behind ? top(cottage) + cottage.depth : top(house) + house.depth]}
          to={[cottageMiddle, behind ? top(house) : top(cottage)]}
          label={feet(sizes.gap)}
          labelAt={[
            -2,
            behind
              ? (top(cottage) + cottage.depth + top(house)) / 2
              : (top(house) + house.depth + top(cottage)) / 2,
          ]}
          anchor="end"
          name="Gap"
          broken={broken("building_gap")}
        />
      )}
      {(inFront || broken("front_setback")) && (
        <Dimension
          from={[cottageMiddle, top(cottage) + cottage.depth]}
          to={[cottageMiddle, lotDepth]}
          label={feet(sizes.front)}
          labelAt={[lotWidth + 2, (top(cottage) + cottage.depth + lotDepth) / 2]}
          anchor="start"
          name="Front"
          broken={broken("front_setback")}
        />
      )}
      <g className="scale-bar" transform={`translate(${lotWidth + 4} ${lotDepth - 1})`}>
        <path d="M0 -1V0H10V-1" />
        <text x={5} y={-text * 0.9}>
          10 ft
        </text>
      </g>
    </svg>
  );
}

type Point = [number, number];

function Dimension({
  from,
  to,
  name,
  label,
  labelAt,
  anchor,
  broken,
}: {
  from: Point;
  to: Point;
  name: string;
  label: string;
  labelAt: Point;
  anchor: "start" | "end";
  broken: boolean;
}) {
  const across = from[1] === to[1];
  const [dx, dy] = across ? [0, 0.9] : [0.9, 0];
  return (
    <g className="dimension" data-broken={broken}>
      <path
        d={`M${from}L${to}M${from[0] - dx} ${from[1] - dy}l${dx * 2} ${dy * 2}M${to[0] - dx} ${to[1] - dy}l${dx * 2} ${dy * 2}`}
      />
      <text x={labelAt[0]} y={labelAt[1]} textAnchor={anchor}>
        {name} {label}
      </text>
    </g>
  );
}

function feet(value: number) {
  return `${Math.floor(value * 10) / 10} ft`;
}
