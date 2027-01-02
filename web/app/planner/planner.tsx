"use client";

import { useEffect, useMemo, useState } from "react";
import type { Report } from "../api";
import { RuleList } from "../rule-list";
import { RulesNote } from "../rules-note";
import { Verdict } from "../verdict";
import { Controls } from "./controls";
import { applyFix, CAN_FIX, type Design, SAMPLE } from "./design";
import { MassingView } from "./massing-view";
import { SitePlan } from "./site-plan";
import { useCheck } from "./use-check";

const answered = ({ specialCases, noSpecialCases }: Design) =>
  noSpecialCases || specialCases.length > 0;

/** The checks run while the user draws. But nothing passes until the user has answered this. */
function withSpecialCases(report: Report, design: Design): Report {
  if (report.status === "pass") {
    return answered(design)
      ? { ...report, message: "You said that no special situation applies to your lot." }
      : {
          ...report,
          status: "information missing",
          message:
            "The ten checks found no problem, but the front and the setbacks can be different on some lots. Say if a special situation applies.",
        };
  }
  if (report.status === "problem found" && !answered(design)) {
    return { ...report, message: `${report.message} Special situations are not answered yet.` };
  }
  return report;
}

function showSpecialCases() {
  const section = document.querySelector<HTMLDetailsElement>("#special-situations");
  if (!section) return;
  section.open = true;
  section.scrollIntoView();
  section.querySelector("input")?.focus({ preventScroll: true });
}

export function Planner() {
  const [design, setDesign] = useState(SAMPLE);
  const [view, setView] = useState<"plan" | "3d">("plan");
  const { report, checking, failed, retry } = useCheck(design);
  const results = useMemo(
    () => new Map(report.results.map((result) => [result.rule_id, result])),
    [report],
  );
  const fixable = report.results.filter(
    (result) => result.status === "problem found" && CAN_FIX.has(result.rule_id),
  );

  // A free host sleeps when idle, so wake it before the first change.
  useEffect(() => {
    fetch("/api/health").catch(() => {});
  }, []);

  return (
    <section className="planner" aria-label="Cottage planner">
      <div className="drawing">
        <div className="sheet">
          <div className="sheet-bar">
            <div className="tabs" role="group" aria-label="View">
              <button type="button" aria-pressed={view === "plan"} onClick={() => setView("plan")}>
                Site plan
              </button>
              <button type="button" aria-pressed={view === "3d"} onClick={() => setView("3d")}>
                3D
              </button>
            </div>
            <button type="button" className="link" onClick={() => setDesign(SAMPLE)}>
              Start again
            </button>
          </div>
          {view === "plan" ? (
            <SitePlan design={design} results={results} onChange={setDesign} />
          ) : (
            <MassingView design={design} height={results.get("height")} />
          )}
          <p className="sheet-note">
            {design.specialCases.length > 0
              ? "No limits are drawn, because a person must say where you may build on this lot."
              : view === "plan"
                ? "Drag a building to move it. Drag the dot to resize the cottage. Keep the cottage out of the hatched area."
                : "The dashed outline is the height limit. The house is only a sketch."}
          </p>
        </div>
        <Controls design={design} onChange={setDesign} />
      </div>

      <div className="results-panel">
        <Verdict
          report={withSpecialCases(report, design)}
          checking={checking}
          failed={failed}
          onRetry={retry}
        >
          {fixable.length > 0 && !checking && !failed && (
            <button
              type="button"
              className="primary"
              onClick={() => setDesign(fixable.reduce(applyFix, design))}
            >
              {fixable.length === 1 ? "Fix it for me" : `Fix ${fixable.length} problems for me`}
            </button>
          )}
          {report.status === "pass" && !answered(design) && !checking && !failed && (
            <button type="button" className="primary" onClick={showSpecialCases}>
              Answer this
            </button>
          )}
        </Verdict>
        <RuleList
          results={report.results}
          onFix={checking || failed ? undefined : (result) => setDesign(applyFix(design, result))}
          canFix={(result) => CAN_FIX.has(result.rule_id)}
        />
        <p className="sheet-note">
          <RulesNote />
        </p>
      </div>
    </section>
  );
}
