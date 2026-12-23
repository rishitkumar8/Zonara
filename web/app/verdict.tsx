import type { ReactNode } from "react";
import type { Report, Status } from "./api";

const HEADINGS: Record<Status, string> = {
  pass: "Passes all ten checks",
  "problem found": "Breaks the rules",
  "information missing": "More information needed",
  "needs a person": "Needs a person to review",
};

export function Verdict({
  report,
  checking = false,
  failed = false,
  onRetry,
  children,
}: {
  report: Report;
  checking?: boolean;
  failed?: boolean;
  onRetry?: () => void;
  children?: ReactNode;
}) {
  const problems = report.results.filter((result) => result.status === "problem found").length;
  const heading =
    report.status === "problem found"
      ? `Breaks ${problems} ${problems === 1 ? "rule" : "rules"}`
      : HEADINGS[report.status];
  if (failed) {
    return (
      <div className="verdict" data-status="information missing" role="alert">
        <h2>Could not check this</h2>
        <p>The checker did not answer. The results below are for an earlier version.</p>
        <button type="button" className="primary" onClick={onRetry}>
          Check again
        </button>
      </div>
    );
  }
  return (
    <div className="verdict" data-status={report.status} data-checking={checking}>
      <div role="status">
        <h2>{heading}</h2>
        <p>{checking ? "Checking your change…" : report.message}</p>
      </div>
      {children}
    </div>
  );
}
