import { LABELS, type Result, type Status } from "./api";
import reviewerNotes from "./reviewer-notes.json";

const BADGES: Record<Status, string> = {
  pass: "Pass",
  "problem found": "Problem",
  "information missing": "Missing",
  "needs a person": "Review",
};

const ORDER: Status[] = ["problem found", "information missing", "needs a person", "pass"];

/** How to show each rule's numbers. Setbacks are minimums, and the rest are maximums. */
const NUMBERS: Record<string, { unit: string; atLeast?: boolean }> = {
  adu_count: { unit: "" },
  cottage_size: { unit: " sq ft" },
  density: { unit: "" },
  floor_area_ratio: { unit: " sq ft" },
  height: { unit: " ft" },
  lot_coverage: { unit: " sq ft" },
  front_setback: { unit: " ft", atLeast: true },
  side_setback: { unit: " ft", atLeast: true },
  rear_setback: { unit: " ft", atLeast: true },
  building_gap: { unit: " ft", atLeast: true },
};

const NOTES: Record<string, { permits: number; tip: string }> = reviewerNotes.rules;

type Props = {
  results: Result[];
  onFix?: (result: Result) => void;
  canFix?: (result: Result) => boolean;
};

export function RuleList({ results, onFix, canFix }: Props) {
  const sorted = results.toSorted((a, b) => ORDER.indexOf(a.status) - ORDER.indexOf(b.status));
  return (
    <ul className="rules">
      {sorted.map((result) => (
        <li key={result.rule_id} data-status={result.status}>
          <details open={result.status !== "pass" || undefined}>
            <summary>
              <span className="badge">{BADGES[result.status]}</span>
              <strong>{result.name}</strong>
              <Numbers result={result} />
            </summary>
            <RuleDetails result={result} />
          </details>
          {result.fix && (
            <p className="fix">
              {result.fix}
              {onFix && canFix?.(result) && (
                <button type="button" onClick={() => onFix(result)}>
                  Fix this
                </button>
              )}
            </p>
          )}
        </li>
      ))}
    </ul>
  );
}

function Numbers({ result: { rule_id, actual, limit } }: { result: Result }) {
  if (actual === null || limit === null) return null;
  const { unit, atLeast } = NUMBERS[rule_id];
  const show = (value: number) => value.toLocaleString("en-US", { maximumFractionDigits: 2 });
  return (
    <span className="numbers">
      <b>{show(actual)}</b> {atLeast ? "min" : "max"} {show(limit)}
      {unit}
    </span>
  );
}

function RuleDetails({ result }: { result: Result }) {
  const note = NOTES[result.rule_id];
  return (
    <div className="rule-details">
      {result.missing_facts.length > 0 ? (
        <p>
          To check this rule, add:{" "}
          {result.missing_facts.map((fact) => LABELS[fact] ?? fact).join(", ")}.
        </p>
      ) : (
        <p>{result.message}</p>
      )}
      <blockquote>
        “{result.quote}”
        <a href={result.source_url} target="_blank" rel="noreferrer">
          Read section {result.section} in the ordinance
        </a>
      </blockquote>
      {note && (
        <p className="reviewer-note">
          <strong>From past city reviews:</strong> {note.tip}
        </p>
      )}
    </div>
  );
}
