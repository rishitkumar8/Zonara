/** Shows which distance each box in the form asks for. */
export function DistanceDiagram() {
  return (
    <svg
      className="diagram"
      viewBox="0 0 330 330"
      role="img"
      aria-label="A lot seen from above. The street is at the front, the house is in the middle and the cottage is behind it. Lines mark the distance from the cottage to the front, rear and side lot lines and to the house."
    >
      <rect x="70" y="26" width="180" height="270" className="lot" />
      <rect x="105" y="170" width="110" height="85" className="building" />
      <rect x="94" y="56" width="80" height="62" className="building cottage" />
      <text x="160" y="217" textAnchor="middle">
        House
      </text>
      <text x="134" y="92" textAnchor="middle">
        Cottage
      </text>
      <text x="160" y="17" textAnchor="middle">
        Rear lot line
      </text>
      <text x="160" y="316" textAnchor="middle">
        Street (front lot line)
      </text>
      <path className="measure" d="M134 26V56M130 26h8M130 56h8" />
      <text x="142" y="45">
        Rear
      </text>
      <path className="measure" d="M70 87H94M70 83v8M94 83v8" />
      <text x="62" y="91" textAnchor="end">
        Side
      </text>
      <path className="measure" d="M134 118V170M130 118h8M130 170h8" />
      <text x="142" y="148">
        To the house
      </text>
      <path className="measure" d="M264 118V296M260 118h8M260 296h8" />
      <text x="273" y="211">
        Front
      </text>
    </svg>
  );
}
