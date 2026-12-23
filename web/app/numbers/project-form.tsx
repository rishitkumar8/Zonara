import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { type Answers, type Errors, type Field, FIELD_GROUPS, type Reading } from "../api";
import { DistanceDiagram } from "./distance-diagram";
import { PdfUpload } from "./pdf-upload";
import specialCases from "../special-cases.json";

type Props = {
  answers: Answers;
  errors: Errors;
  checking: boolean;
  canReadPdf: boolean;
  reading: Reading | null;
  onChange: (answers: Answers) => void;
  onExample: () => void;
  onRead: (reading: Reading) => void;
  onSubmit: () => void;
};

export function ProjectForm({
  answers,
  errors,
  checking,
  canReadPdf,
  reading,
  onChange,
  onExample,
  onRead,
  onSubmit,
}: Props) {
  // Keep the reading that was confirmed, so that a new PDF needs a new confirmation.
  const [confirmed, setConfirmed] = useState<Reading | null>(null);
  const [askToConfirm, setAskToConfirm] = useState(false);
  const form = useRef<HTMLFormElement>(null);
  const slow = useSlow(checking);

  useEffect(() => {
    form.current?.querySelector<HTMLElement>("[aria-invalid=true], [role=alert]")?.focus();
  }, [errors, askToConfirm]);

  function setValue(key: string, value: string) {
    onChange({ ...answers, values: { ...answers.values, [key]: value } });
  }

  function toggleCase(name: string, checked: boolean) {
    const others = answers.specialCases.filter((other) => other !== name);
    onChange({
      ...answers,
      specialCases: checked ? [...others, name] : others,
      noSpecialCases: false,
    });
  }

  return (
    <form
      ref={form}
      noValidate
      onSubmit={(event) => {
        event.preventDefault();
        const unconfirmed = reading !== null && confirmed !== reading;
        setAskToConfirm(unconfirmed);
        if (!checking && !unconfirmed) onSubmit();
      }}
    >
      <h1>Check the numbers from your plans</h1>
      <p className="intro">
        Zonara compares them with ten city zoning rules, and shows the rule behind each result. It
        covers one new detached cottage on a Neighborhood Residential lot that already has a house.
        No drawings yet? <Link href="/">Use the planner</Link>.
      </p>
      <p>
        Leave a box empty if you don’t know the answer.{" "}
        <button type="button" className="link" onClick={onExample}>
          Fill in an example project
        </button>
      </p>

      {canReadPdf && <PdfUpload onRead={onRead} />}
      {reading && (
        <p className="notice" role="status">
          <strong>Compare every number with your PDF.</strong> The page is shown beside each value
          that was found. Anything unclear was left empty.
        </p>
      )}

      <fieldset>
        <legend>Special situations</legend>
        <p className="help">If any of these apply, a person needs to review the project instead.</p>
        <label className="choice">
          <input
            type="checkbox"
            checked={answers.noSpecialCases}
            onChange={(event) =>
              onChange({ ...answers, specialCases: [], noSpecialCases: event.target.checked })
            }
          />
          <strong>None of these apply</strong>
        </label>
        {Object.entries(specialCases).map(([name, label]) => (
          <label key={name} className="choice">
            <input
              type="checkbox"
              checked={answers.specialCases.includes(name)}
              onChange={(event) => toggleCase(name, event.target.checked)}
            />
            {label}
          </label>
        ))}
      </fieldset>

      {FIELD_GROUPS.map((group) => (
        <fieldset key={group.title}>
          <legend>{group.title}</legend>
          {group.title === "Distances from the cottage" && <DistanceDiagram />}
          <div className="fields">
            {group.fields.map((field) => (
              <FieldInput
                key={field.key}
                field={field}
                value={answers.values[field.key] ?? ""}
                error={errors[field.key]}
                note={reading ? noteFor(field.key, reading) : undefined}
                onChange={(value) => setValue(field.key, value)}
              />
            ))}
          </div>
        </fieldset>
      ))}

      <fieldset>
        <legend>Application date</legend>
        <div className="fields">
          <FieldInput
            field={{
              key: "application_date",
              label: "Date you applied or plan to apply",
              help: "Optional. These rules only cover applications from January 21, 2026.",
            }}
            type="date"
            value={answers.values.application_date ?? ""}
            error={errors.application_date}
            note={reading ? noteFor("application_date", reading) : undefined}
            onChange={(value) => setValue("application_date", value)}
          />
        </div>
      </fieldset>

      {reading && (
        <label className="choice confirm">
          <input
            type="checkbox"
            checked={confirmed === reading}
            aria-invalid={askToConfirm && confirmed !== reading}
            aria-describedby="confirm-error"
            onChange={(event) => setConfirmed(event.target.checked ? reading : null)}
          />
          I compared these answers with my PDF and corrected any mistakes
        </label>
      )}
      <p id="confirm-error" role="status" className="field-error">
        {askToConfirm && confirmed !== reading && "Tick the box above before checking."}
      </p>

      {errors.form && (
        <p role="alert" tabIndex={-1} className="form-error">
          {errors.form}
        </p>
      )}
      <button type="submit" className="primary" aria-disabled={checking}>
        {checking ? "Checking…" : "Check my project"}
      </button>
      <p role="status" className="help">
        {slow && "The free server is waking up. This can take about a minute."}
      </p>
    </form>
  );
}

/** Say where a value came from, so the user can compare it with the PDF. */
function noteFor(key: string, reading: Reading) {
  if (reading.conflicting.includes(key)) return "The PDF gives more than one value";
  const found = reading.facts[key];
  return found ? `Page ${found.page}: ${found.value}` : "Not found in the PDF";
}

function FieldInput({
  field,
  value,
  error,
  note,
  type = "text",
  onChange,
}: {
  field: Field;
  value: string;
  error?: string;
  note?: string;
  type?: "text" | "date";
  onChange: (value: string) => void;
}) {
  const { key, label, unit, help, yesNo } = field;
  const shared = {
    id: key,
    value,
    "aria-invalid": Boolean(error),
    "aria-describedby": [help && `${key}-help`, note && `${key}-note`, error && `${key}-error`]
      .filter(Boolean)
      .join(" "),
  };
  return (
    <div className="field">
      <label htmlFor={key}>
        {label}
        {unit && <span className="unit"> ({unit})</span>}
      </label>
      {help && (
        <p id={`${key}-help`} className="help">
          {help}
        </p>
      )}
      {yesNo ? (
        <select {...shared} onChange={(event) => onChange(event.target.value)}>
          <option value="">I don’t know</option>
          <option value="yes">Yes</option>
          <option value="no">No</option>
        </select>
      ) : (
        <input
          {...shared}
          type={type}
          inputMode={type === "text" ? "decimal" : undefined}
          autoComplete="off"
          onChange={(event) => onChange(event.target.value)}
        />
      )}
      {note && (
        <p id={`${key}-note`} className="source">
          {note}
        </p>
      )}
      {error && (
        <p id={`${key}-error`} className="field-error">
          {error}
        </p>
      )}
    </div>
  );
}

/** True once `active` has lasted four seconds. */
function useSlow(active: boolean) {
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    if (!active) return;
    const timer = setTimeout(() => setSlow(true), 4000);
    return () => {
      clearTimeout(timer);
      setSlow(false);
    };
  }, [active]);
  return slow;
}
