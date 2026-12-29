import { useEffect, useRef, useState } from "react";
import { DATE_FIELD, type Field, FIELD_GROUPS, LABELS } from "../api";
import {
  choose,
  correct,
  type Correction,
  type Corrections,
  type FoundField,
  nameOf,
  partlyReadPages,
  type PlanReading,
  show,
  showFound,
  type State,
  STATES,
  stateOf,
  tidy,
  toAnswer,
  unreadPages,
  unitsFor,
} from "./review";

const GROUPS = [...FIELD_GROUPS, { title: "Application date", fields: [DATE_FIELD] }];

type Props = {
  plan: PlanReading;
  corrections: Corrections;
  onCorrect: (corrections: Corrections) => void;
  onRestart: () => void;
  onDone: () => void;
};

export function PlanReview({ plan, corrections, onCorrect, onRestart, onDone }: Props) {
  const [compared, setCompared] = useState(false);
  const [reminded, setReminded] = useState(false);
  const box = useRef<HTMLInputElement>(null);
  const { fields, pages, special_cases } = plan.prediction;

  const states = Object.keys(fields).map((key) => stateOf(fields[key], corrections[key]));
  const count = (...wanted: State[]) => states.filter((state) => wanted.includes(state)).length;
  const nothing = Object.values(fields).every((found) => !found.reading?.mentions.length);

  const unread = unreadPages(plan);
  const partly = partlyReadPages(plan);
  const one = unread.length === 1;
  const readable = pages - unread.length;
  const total = `${pages} ${pages === 1 ? "page" : "pages"}`;
  const place = 0 < readable && readable < pages ? `${readable} of ${total}` : total;

  function setCorrection(key: string, correction?: Correction) {
    const { [key]: _, ...others } = corrections;
    onCorrect(correction ? { ...others, [key]: correction } : others);
  }

  return (
    <>
      <h1>{nothing ? "No numbers found in this PDF" : "Check what Zonara read"}</h1>
      <p className="notice">
        <strong>Zonara can misread a plan.</strong> Compare every number with your PDF. These numbers
        are not verified, and this page is not city approval.
      </p>
      {unread.length > 0 && (
        <p className="notice" role="alert">
          <strong>Zonara could not read {nameOf(unread)}.</strong>{" "}
          {one ? "It looks like a scan or a picture." : "They look like scans or pictures."} Numbers
          on {one ? "it" : "them"} may be missing below. Check {one ? "that page" : "those pages"}{" "}
          yourself and type the numbers in.
        </p>
      )}
      {partly.length > 0 && (
        <p className="notice" role="alert">
          <strong>Zonara could not read some letters on {nameOf(partly)}.</strong> The PDF does not
          say which letters they are. Sizes in the drawing may be missing below. Compare them
          yourself.
        </p>
      )}
      <p role="status">
        {nothing
          ? unread.length > 0
            ? "Zonara found no numbers in the text that it could read. Add them below, or choose a PDF with text."
            : "Zonara did not recognise the words in this plan. Add the numbers below, or choose another PDF."
          : `In ${place}: ${count("found")} found, ${count("check", "unclear", "unreadable")} to look at, ${count("missing")} not found, ${count("changed", "absent")} changed by you.`}
      </p>
      <div className="actions">
        <button type="button" onClick={onRestart}>
          Choose another PDF
        </button>
      </div>

      {GROUPS.map((group) => (
        <section key={group.title} className="review-group">
          <h2>{group.title}</h2>
          <ul>
            {group.fields.map((field) => (
              <ReviewItem
                key={field.key}
                field={field}
                found={fields[field.key]}
                pictures={plan.pictures[field.key] ?? []}
                correction={corrections[field.key]}
                onCorrect={(correction) => setCorrection(field.key, correction)}
              />
            ))}
          </ul>
        </section>
      ))}

      <section className="review-group">
        <h2>Special situations</h2>
        <div className="review-note">
          {special_cases.mentions.length > 0 ? (
            <>
              <p>The PDF says this. You answer it yourself in the next step.</p>
              <ul>
                {special_cases.mentions.map((mention) => (
                  <li key={mention.page + mention.text}>
                    Page {mention.page}: <q>{tidy(mention.text)}</q>
                  </li>
                ))}
              </ul>
            </>
          ) : (
            <p>
              Nothing found about shorelines, protected trees and similar. You answer this yourself
              in the next step.
            </p>
          )}
        </div>
      </section>

      <label className="choice confirm">
        <input
          ref={box}
          type="checkbox"
          checked={compared}
          aria-invalid={reminded && !compared}
          aria-describedby="compared-error"
          onChange={(event) => setCompared(event.target.checked)}
        />
        I compared these numbers with my PDF and corrected any mistakes
      </label>
      <p id="compared-error" role="alert" className="field-error">
        {reminded && !compared && "Tick the box above first."}
      </p>
      <button
        type="button"
        className="primary"
        onClick={() => {
          if (compared) return onDone();
          setReminded(true);
          box.current?.focus();
        }}
      >
        Use these numbers
      </button>
      <p className="help">
        Next you can fill the gaps and run the ten zoning checks. Nothing is saved: the PDF and your
        changes are gone when you close or reload this page.
      </p>
      <details className="help">
        <summary>How did Zonara read this?</summary>
        <p>
          With fixed word patterns (“{plan.prediction.reader}”), such as “lot size” next to a number.
          It is not AI and does not know how sure it is, so Zonara shows no percentage. Plans use many
          words that it does not know yet.
        </p>
      </details>
    </>
  );
}

function ReviewItem({
  field,
  found,
  pictures,
  correction,
  onCorrect,
}: {
  field: Field;
  found: FoundField;
  pictures: (string | null)[];
  correction?: Correction;
  onCorrect: (correction?: Correction) => void;
}) {
  const [editing, setEditing] = useState(false);
  const edit = useRef<HTMLButtonElement>(null);
  const back = useRef(false);
  const state = stateOf(found, correction);
  const original = showFound(found, field);
  const mentions = found.reading?.mentions ?? [];

  // After an edit, the keyboard goes back to where it was.
  useEffect(() => {
    if (!editing && back.current) edit.current?.focus();
    back.current = false;
  }, [editing]);

  function undo() {
    onCorrect();
    edit.current?.focus();
  }

  function finish(result?: Correction) {
    if (result) onCorrect(result);
    back.current = true;
    setEditing(false);
  }

  return (
    <li id={`review-${field.key}`} data-review={state}>
      <div className="review-head">
        <h3>{field.label}</h3>
        <span className="badge">{STATES[state]}</span>
      </div>

      {correction ? (
        <>
          <p className="review-value">
            {correction === "absent" ? "Empty" : show(correction.value, field)}
          </p>
          <p className="review-original">
            <strong>Zonara read:</strong>{" "}
            {original || (mentions.length > 0 ? "more than one possible value" : "nothing")}
          </p>
        </>
      ) : (
        original && <p className="review-value">{original}</p>
      )}
      {!correction && <p className="help">{explain(state, found, field)}</p>}

      {mentions.length > 0 && (
        <ul className="evidence">
          {mentions.map((mention, index) => (
            <li key={index}>
              <p>
                Page {mention.page}: <q>{tidy(found.snippets[index] ?? mention.text ?? "")}</q>
              </p>
              {pictures[index] ? (
                // The picture is made for this reply, so there is nothing for next/image to improve.
                <img
                  src={pictures[index]}
                  alt={`Part of page ${mention.page}, with a frame around “${mention.text}”`}
                />
              ) : (
                <p className="help">No picture for this one. Look for these words on the page.</p>
              )}
              {state === "unclear" && mention.value !== null && (
                <button type="button" onClick={() => onCorrect(choose(mention))}>
                  Use {show(choose(mention).value, field)}
                  <span className="hidden"> for “{field.label}”</span>
                </button>
              )}
            </li>
          ))}
        </ul>
      )}

      {editing ? (
        <Editor
          field={field}
          start={correction && correction !== "absent" ? correction.value : firstValue(found)}
          onSave={finish}
          onCancel={() => finish()}
        />
      ) : (
        <div className="review-actions">
          <button ref={edit} type="button" onClick={() => setEditing(true)}>
            {original || correction ? "Change" : "Type it in"}
            <span className="hidden"> “{field.label}”</span>
          </button>
          {correction && (
            <button type="button" className="link" onClick={undo}>
              Undo my change<span className="hidden"> to “{field.label}”</span>
            </button>
          )}
        </div>
      )}
    </li>
  );
}

/** What the state means for this field, and what to do. */
function explain(state: State, { reading, reason }: FoundField, field: Field): string {
  const other = (reading?.mentions ?? []).flatMap((mention) => mention.could_be);
  const names = [...new Set(other)].filter((key) => key !== field.key).map((key) => LABELS[key]);
  switch (state) {
    case "found":
      return "Compare it with your PDF.";
    case "check":
      return reading?.state === "range"
        ? "The PDF gives a range. Type the one value that you plan."
        : "The PDF says “about”. Type the exact value if you know it.";
    case "unclear":
      return names.length > 0
        ? `The label could also mean: ${names.join("; ")}. Zonara did not choose.`
        : `${reason ?? "The PDF gives different values."} Zonara did not choose.`;
    case "unreadable":
      return reason ?? "There is a label, but no value that Zonara can read.";
    default:
      return "Zonara did not see this in the PDF. It may still be there, in other words.";
  }
}

function firstValue(found: FoundField): string {
  return found.status === "found" ? toAnswer(found.reading?.value ?? null) : "";
}

function Editor({
  field,
  start,
  onSave,
  onCancel,
}: {
  field: Field;
  start: string;
  onSave: (correction: Correction) => void;
  onCancel: () => void;
}) {
  const units = unitsFor(field);
  const [text, setText] = useState(start);
  const [unit, setUnit] = useState(units[0]);
  const [error, setError] = useState("");
  const input = useRef<HTMLInputElement & HTMLSelectElement>(null);
  const id = `edit-${field.key}`;
  const shared = {
    ref: input,
    id,
    value: text,
    "aria-invalid": Boolean(error),
    "aria-describedby": `${id}-help ${id}-error`,
  };

  useEffect(() => input.current?.focus(), []);

  return (
    <form
      className="review-editor"
      noValidate
      onSubmit={(event) => {
        event.preventDefault();
        const result = correct(field, text, unit);
        if ("correction" in result) return onSave(result.correction);
        setError(result.error);
        input.current?.focus();
      }}
      onKeyDown={(event) => event.key === "Escape" && onCancel()}
    >
      <label htmlFor={id}>Your value for “{field.label}”</label>
      <p id={`${id}-help`} className="help">
        {field.help}
      </p>
      <div className="review-input">
        {field.yesNo ? (
          <select {...shared} onChange={(event) => setText(event.target.value)}>
            <option value="">Choose</option>
            <option value="yes">Yes</option>
            <option value="no">No</option>
          </select>
        ) : (
          <input
            {...shared}
            type={field.key === DATE_FIELD.key ? "date" : "text"}
            autoComplete="off"
            onChange={(event) => setText(event.target.value)}
          />
        )}
        {units.length > 1 ? (
          <select
            aria-label="Unit"
            value={unit}
            onChange={(event) => setUnit(event.target.value)}
          >
            {units.map((name) => (
              <option key={name}>{name}</option>
            ))}
          </select>
        ) : (
          units[0] && <span className="unit">{units[0]}</span>
        )}
      </div>
      <p id={`${id}-error`} role="alert" className="field-error">
        {error}
      </p>
      <div className="review-actions">
        <button type="submit" className="primary">
          Save
        </button>
        <button type="button" onClick={onCancel}>
          Cancel
        </button>
        <button type="button" onClick={() => onSave("absent")}>
          Leave this empty
        </button>
      </div>
    </form>
  );
}
