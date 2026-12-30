import type { Report } from "../api";
import { RuleList } from "../rule-list";
import { RulesNote } from "../rules-note";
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
        Zonara checks the numbers you enter, not whether they were measured correctly. <RulesNote />
      </p>
    </article>
  );
}
