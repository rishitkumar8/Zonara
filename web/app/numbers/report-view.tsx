import type { Report } from "../api";
import { RuleList } from "../rule-list";
import { Verdict } from "../verdict";

export function ReportView({ report, onEdit }: { report: Report; onEdit: () => void }) {
  return (
    <article className="report">
      <h1>Your zoning report</h1>
      <Verdict report={report} />
      <div className="actions">
        <button type="button" className="primary" onClick={onEdit}>
          Change my numbers
        </button>
        <button type="button" onClick={() => window.print()}>
          Print or save as PDF
        </button>
      </div>
      <RuleList results={report.results} />
      <p className="help">
        Zonara checks the numbers you enter, not whether they were measured correctly. The limits
        come from Seattle Ordinance 127376, saved on {formatDate(report.rules_saved_on)}. Later
        changes to the city code are not included.
      </p>
    </article>
  );
}

function formatDate(day: string) {
  return new Date(`${day}T00:00:00Z`).toLocaleDateString("en-US", {
    dateStyle: "long",
    timeZone: "UTC",
  });
}
