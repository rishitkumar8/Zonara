import Link from "next/link";
import { Planner } from "./planner/planner";
import reviewerNotes from "./reviewer-notes.json";

const TOPICS = [
  ["height", "Height"],
  ["lot_coverage", "Lot coverage"],
  ["floor_area_ratio", "Floor area ratio"],
  ["rear_setback", "Rear setback"],
  ["cottage_size", "Unit floor area"],
  ["front_setback", "Front setback"],
  ["side_setback", "Side setback"],
  ["building_gap", "Gap between buildings"],
] as const;

export default function Home() {
  const { rules, total_comments, total_permits } = reviewerNotes;
  const most = Math.max(...TOPICS.map(([id]) => rules[id].permits));

  return (
    <main>
      <div className="mat">
        <div className="hero">
          <h1>Will your backyard cottage pass Seattle zoning?</h1>
          <p>
            This example breaks two rules. Drag the cottage and watch ten city rules check it as it
            moves, then set the sizes to match your own lot. Zonara covers one new cottage behind a
            house on a Neighborhood Residential lot.
          </p>
        </div>
        <Planner />
      </div>

      <section className="story">
        <div>
          <h2>What city reviewers write about most</h2>
          <p>
            Seattle publishes the comments its reviewers send back to applicants. Zonara counts{" "}
            {total_comments.toLocaleString("en-US")} zoning comments on {total_permits} permits, and
            shows what reviewers asked for beside each rule.
          </p>
          <p className="help">
            <a href="https://data.seattle.gov/d/e285-aq8h">City of Seattle plan comments</a>, 2022
            to September 2025, all project types. A mention is not always a mistake. The comments
            are older than today’s rules, so they never decide a result.
          </p>
        </div>
        <table className="bars">
          <caption>Permits with a zoning comment that mentions each topic</caption>
          <tbody>
            {TOPICS.map(([id, label]) => (
              <tr key={id}>
                <th scope="row">{label}</th>
                <td>
                  <span className="bar" style={{ width: `${(rules[id].permits / most) * 82}%` }} />
                  {rules[id].permits}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="story">
        <div>
          <h2>Every result can be checked</h2>
          <p>
            No AI decides whether a design passes. Each rule is a small piece of code, so the same
            drawing always gets the same answer.
          </p>
        </div>
        <dl className="facts">
          <div>
            <dt>The city’s own words</dt>
            <dd>
              Each result quotes the rule and opens the ordinance at the right page. Limits live in
              one file, apart from the code.
            </dd>
          </div>
          <div>
            <dt>62 test applications</dt>
            <dd>
              The checks match the known answer for all 62 made-up projects, including 40 kept apart
              for the final accuracy test.
            </dd>
          </div>
          <div>
            <dt>Honest about limits</dt>
            <dd>
              Missing facts are never guessed. Shorelines, protected trees and other special
              situations go to a person.
            </dd>
          </div>
          <div>
            <dt>Reads your plan PDF</dt>
            <dd>
              Zonara finds numbers in a PDF and shows where each one came from. It misses many, so
              you check and correct them before anything is compared with the rules.
            </dd>
          </div>
        </dl>
      </section>

      <section className="closing">
        <h2>Already have finished plans?</h2>
        <p>
          Let Zonara find the numbers in your PDF, or type them yourself. Then get a report you can
          print.
        </p>
        <div className="closing-links">
          <Link href="/plans" className="button primary">
            Read my PDF
          </Link>
          <Link href="/numbers" className="button">
            Type my numbers
          </Link>
        </div>
      </section>
    </main>
  );
}
