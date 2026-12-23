import { useEffect, useRef, useState } from "react";
import { type Answers, type Errors, type Field, FIELD_GROUPS } from "./api";
import { DistanceDiagram } from "./distance-diagram";
import specialCases from "./special-cases.json";

type Props = {
  answers: Answers;
  errors: Errors;
  checking: boolean;
  onChange: (answers: Answers) => void;
  onExample: () => void;
  onSubmit: () => void;
};

export function ProjectForm({ answers, errors, checking, onChange, onExample, onSubmit }: Props) {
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
      <h1>Check your Seattle backyard cottage before you apply</h1>
      <p className="intro">
        Enter the numbers from your plans. Zonara compares them with ten city zoning rules and shows
        the rule behind each result. It covers one new detached cottage on a Neighborhood
        Residential lot that already has a house.
      </p>
      <p>
        Leave a box empty if you don’t know the answer.{" "}
        <button type="button" className="link" onClick={onExample}>
          Fill in an example project
        </button>
      </p>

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
  type = "text",
  onChange,
}: {
  field: Field;
  value: string;
  error?: string;
  type?: "text" | "date";
  onChange: (value: string) => void;
}) {
  const { key, label, unit, help, yesNo } = field;
  const shared = {
    id: key,
    value,
    "aria-invalid": Boolean(error),
    "aria-describedby": [help && `${key}-help`, error && `${key}-error`].filter(Boolean).join(" "),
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
