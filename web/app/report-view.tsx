import { LABELS, type Report, type Result, type Status } from "./api";

const HEADINGS: Record<Status, string> = {
  pass: "No zoning problems found",
  "problem found": "Zoning problems found",
  "information missing": "More information needed",
  "needs a person": "A person needs to review this project",
};

const BADGES: Record<Status, string> = {
  pass: "Pass",
  "problem found": "Problem",
  "information missing": "Missing",
  "needs a person": "Review",
};

const ORDER: Status[] = ["problem found", "information missing", "needs a person", "pass"];

export function ReportView({ report, onEdit }: { report: Report; onEdit: () => void }) {
  const results = report.results.toSorted(
    (a, b) => ORDER.indexOf(a.status) - ORDER.indexOf(b.status),
  );
  const unconfirmed = results.filter((result) => !result.rule_confirmed).length;

  return (
    <article>
      <div className="summary" data-status={report.status}>
        <h1>{HEADINGS[report.status]}</h1>
        <p>{report.message}</p>
      </div>
      <div className="actions">
        <button type="button" className="primary" onClick={onEdit}>
          Change my numbers
        </button>
        <button type="button" onClick={() => window.print()}>
          Print or save as PDF
        </button>
      </div>
      {unconfirmed > 0 && (
        <p className="notice">
          <strong>Check before relying on this:</strong>{" "}
          {unconfirmed === results.length ? "these rules have" : `${unconfirmed} of these rules have`}{" "}
          not been compared with the current city code yet.
        </p>
      )}
      {results.length > 0 && (
        <ul className="results">
          {results.map((result) => (
            <ResultRow key={result.rule_id} result={result} />
          ))}
        </ul>
      )}
      <p className="help">
        Rules saved on {formatDate(report.rules_saved_on)}. Zonara checks the numbers you enter, not
        whether they were measured correctly.
      </p>
    </article>
  );
}

function ResultRow({ result }: { result: Result }) {
  const missing = result.missing_facts.map((fact) => LABELS[fact] ?? fact);
  return (
    <li data-status={result.status}>
      <span className="badge">{BADGES[result.status]}</span>
      <div>
        <h2>{result.name}</h2>
        {missing.length > 0 ? (
          <>
            <p>To check this rule, add:</p>
            <ul>
              {missing.map((label) => (
                <li key={label}>{label}</li>
              ))}
            </ul>
          </>
        ) : (
          <p>{result.message}</p>
        )}
        <a href={result.source_url}>Seattle Municipal Code {result.section}</a>
      </div>
    </li>
  );
}

function formatDate(day: string) {
  return new Date(`${day}T00:00:00Z`).toLocaleDateString("en-US", {
    dateStyle: "long",
    timeZone: "UTC",
  });
}
