import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { type Answers, DATE_FIELD, type Errors, type Field, FIELD_GROUPS } from "../api";
import { DistanceDiagram } from "./distance-diagram";
import specialCases from "../special-cases.json";

type Props = {
  answers: Answers;
  errors: Errors;
  checking: boolean;
  /** Says where a value came from, if it was read from a PDF. */
  noteFor?: (key: string) => string | undefined;
  onChange: (answers: Answers) => void;
  onExample: () => void;
  onSubmit: () => void;
};

export function ProjectForm({
  answers,
  errors,
  checking,
  noteFor,
  onChange,
  onExample,
  onSubmit,
}: Props) {
  const form = useRef<HTMLFormElement>(null);
  const slow = useSlow(checking);

  useEffect(() => {
    form.current?.querySelector<HTMLElement>("[aria-invalid=true], [role=alert]")?.focus();
  }, [errors]);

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
        if (!checking) onSubmit();
      }}
    >
      <h1>Check the numbers from your plans</h1>
      <p className="intro">
        Zonara compares them with ten city zoning rules, and shows the rule behind each result. It
        covers one new detached cottage on a Neighborhood Residential lot that already has a house.
        No drawings yet? <Link href="/">Use the planner</Link>.{" "}
        {!noteFor && (
          <>
            Have a PDF? <Link href="/plans">Let Zonara find the numbers</Link>.
          </>
        )}
      </p>
      <p>
        Leave a box empty if you don’t know the answer.{" "}
        <button type="button" className="link" onClick={onExample}>
          Fill in an example project
        </button>
      </p>

      {noteFor && (
        <p className="notice">
          <strong>These are the numbers from your review.</strong> The words under each box say where
          a number came from. Anything unclear was left empty.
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
                note={noteFor?.(field.key)}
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
            field={DATE_FIELD}
            type="date"
            value={answers.values.application_date ?? ""}
            error={errors.application_date}
            note={noteFor?.("application_date")}
            onChange={(value) => setValue("application_date", value)}
          />
        </div>
      </fieldset>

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
