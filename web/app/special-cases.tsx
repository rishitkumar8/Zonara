import specialCases from "./special-cases.json";

type Props = {
  chosen: string[];
  noneApply: boolean;
  onChange: (chosen: string[], noneApply: boolean) => void;
};

/** The same question in the planner and in the form. Only the user can answer it. */
export function SpecialCases({ chosen, noneApply, onChange }: Props) {
  return (
    <>
      <p className="help">
        <strong>Zonara cannot find these for you,</strong> not from an address, a drawing or a PDF.
        If one applies, or you are not sure, tick it. Zonara will not check the project. Ask the
        city or a design professional to review it, because Zonara has no reviewers.
      </p>
      <label className="choice">
        <input
          type="checkbox"
          checked={noneApply}
          onChange={(event) => onChange([], event.target.checked)}
        />
        <strong>None of these apply</strong>
      </label>
      {Object.entries(specialCases).map(([name, label]) => (
        <label key={name} className="choice">
          <input
            type="checkbox"
            checked={chosen.includes(name)}
            onChange={(event) => {
              const others = chosen.filter((other) => other !== name);
              onChange(event.target.checked ? [...others, name] : others, false);
            }}
          />
          {label}
        </label>
      ))}
    </>
  );
}
