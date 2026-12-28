import { type Lot, scaleLength, toPath } from "./lots";

/** The lot to scale, drawn from the city's own points. North is up. */
export function LotMap({ lot }: { lot: Lot }) {
  const [width, height] = lot.size;
  const [x, y] = [lot.place[0], height - lot.place[1]];
  const text = Math.max(width, height) / 26;
  const scale = scaleLength(width);
  return (
    <svg
      className="lot-map"
      viewBox={`0 0 ${width} ${height}`}
      style={{ fontSize: text, maxWidth: `${(34 * width) / height}rem` }}
      role="img"
      aria-label={`Outline of lot ${lot.pin} at ${lot.address}, with the lots around it. North is up.`}
    >
      {/* Even-odd filling leaves the holes open. */}
      <path d={toPath(lot.neighbors, height)} fillRule="evenodd" className="other-lots" />
      <path d={toPath(lot.parts, height)} fillRule="evenodd" className="found-lot" />
      <circle cx={x} cy={y} r={text / 2.5} className="address-point" />
      <g transform={`translate(${width - text * 1.5} ${text * 2.6})`} className="map-key">
        <path d={`M0 0V${-text}M${-text / 3} ${-text * 0.6}L0 ${-text}L${text / 3} ${-text * 0.6}`} />
        <text y={-text * 1.3}>N</text>
      </g>
      <g transform={`translate(${text} ${height - text * 0.8})`} className="map-key">
        <path d={`M0 ${-text / 3}V0H${scale}V${-text / 3}`} />
        <text x={scale / 2} y={-text * 0.5}>
          {scale} ft
        </text>
      </g>
    </svg>
  );
}
