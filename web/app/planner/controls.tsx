import { useId, useState } from "react";
import specialCases from "../special-cases.json";
import { type Building, type BuildingName, type Design, fitToLot, measure } from "./design";

type Props = { design: Design; onChange: (design: Design) => void };

export function Controls({ design, onChange }: Props) {
  const set = (change: Partial<Design>) => onChange(fitToLot({ ...design, ...change }));
  const setBuilding = (name: BuildingName, change: Partial<Building>) =>
    set({ [name]: { ...design[name], ...change } });
  const { house, cottage, lotDepth, lotWidth } = design;

  return (
    <div className="controls">
      <fieldset>
        <legend>Cottage</legend>
        <Stepper
          label="Width"
          unit="ft"
          value={cottage.width}
          min={8}
          max={lotWidth}
          onChange={(width) => setBuilding("cottage", { width })}
        />
        <Stepper
          label="Depth"
          unit="ft"
          value={cottage.depth}
          min={8}
          max={lotDepth}
          onChange={(depth) => setBuilding("cottage", { depth })}
        />
        <Stepper
          label="From left side"
          unit="ft"
          value={cottage.x}
          min={0}
          max={lotWidth - cottage.width}
          onChange={(x) => setBuilding("cottage", { x })}
        />
        <Stepper
          label="From rear"
          unit="ft"
          value={measure(design).rear}
          min={0}
          max={lotDepth - cottage.depth}
          onChange={(rear) => setBuilding("cottage", { y: lotDepth - cottage.depth - rear })}
        />
        <Stepper
          label="Floors"
          value={cottage.floors}
          min={1}
          max={3}
          onChange={(floors) => setBuilding("cottage", { floors })}
        />
        <Stepper
          label="Bedrooms"
          value={design.bedrooms}
          min={0}
          max={6}
          onChange={(bedrooms) => set({ bedrooms })}
        />
        <Stepper
          label="Height"
          unit="ft"
          value={design.height}
          min={8}
          max={60}
          onChange={(height) => set({ height })}
        />
        <Stepper
          label="Roof rise"
          unit="in per 12"
          value={design.roofRise}
          min={0}
          max={12}
          onChange={(roofRise) => set({ roofRise })}
        />
      </fieldset>
      <fieldset>
        <legend>Lot and house</legend>
        <Stepper
          label="Lot width"
          unit="ft"
          value={lotWidth}
          min={20}
          max={200}
          onChange={(value) => set({ lotWidth: value })}
        />
        <Stepper
          label="Lot depth"
          unit="ft"
          value={lotDepth}
          min={40}
          max={250}
          onChange={(value) => set({ lotDepth: value })}
        />
        <Stepper
          label="House width"
          unit="ft"
          value={house.width}
          min={8}
          max={lotWidth}
          onChange={(width) => setBuilding("house", { width })}
        />
        <Stepper
          label="House depth"
          unit="ft"
          value={house.depth}
          min={8}
          max={lotDepth}
          onChange={(depth) => setBuilding("house", { depth })}
        />
        <Stepper
          label="House floors"
          value={house.floors}
          min={1}
          max={3}
          onChange={(floors) => setBuilding("house", { floors })}
        />
        <Stepper
          label="Porches, sheds"
          unit="sq ft"
          step={10}
          value={design.otherCovered}
          min={0}
          max={5000}
          onChange={(otherCovered) => set({ otherCovered })}
        />
        <Stepper
          label="Other ADUs"
          value={design.attachedAdus}
          min={0}
          max={4}
          onChange={(attachedAdus) => set({ attachedAdus })}
        />
        <label className="choice">
          <input
            type="checkbox"
            checked={design.onAlley}
            onChange={(event) => set({ onAlley: event.target.checked })}
          />
          There is an alley behind the lot
        </label>
      </fieldset>
      <details>
        <summary>
          Special situations
          <span>{design.specialCases.length || "None"} selected</span>
        </summary>
        <p className="help">If any of these apply, a person needs to review the project.</p>
        {Object.entries(specialCases).map(([name, label]) => (
          <label key={name} className="choice">
            <input
              type="checkbox"
              checked={design.specialCases.includes(name)}
              onChange={(event) =>
                set({
                  specialCases: event.target.checked
                    ? [...design.specialCases, name]
                    : design.specialCases.filter((other) => other !== name),
                })
              }
            />
            {label}
          </label>
        ))}
      </details>
    </div>
  );
}

function Stepper({
  label,
  unit,
  value,
  min,
  max,
  step = 1,
  onChange,
}: {
  label: string;
  unit?: string;
  value: number;
  min: number;
  max: number;
  step?: number;
  onChange: (value: number) => void;
}) {
  const id = useId();
  // While the user types, keep their text even if it is not a usable number yet.
  const [draft, setDraft] = useState<string | null>(null);
  const change = (next: number) => onChange(Math.min(Math.max(next, min), max));

  function type(text: string) {
    setDraft(text);
    const next = Number(text);
    if (text.trim() && next >= min && next <= max) onChange(next);
  }

  function finish() {
    const next = Number(draft);
    if (draft?.trim() && Number.isFinite(next)) change(next);
    setDraft(null);
  }

  return (
    <div className="stepper">
      <label htmlFor={id}>
        {label}
        {unit && <small> {unit}</small>}
      </label>
      <span className="stepper-box">
        <button
          type="button"
          tabIndex={-1}
          aria-hidden="true"
          disabled={value <= min}
          onClick={() => change(value - step)}
        >
          −
        </button>
        <input
          id={id}
          inputMode="decimal"
          value={draft ?? String(value)}
          onChange={(event) => type(event.target.value)}
          onBlur={finish}
          onKeyDown={(event) => {
            if (event.key !== "ArrowUp" && event.key !== "ArrowDown") return;
            event.preventDefault();
            setDraft(null);
            change(value + (event.key === "ArrowUp" ? step : -step));
          }}
        />
        <button
          type="button"
          tabIndex={-1}
          aria-hidden="true"
          disabled={value >= max}
          onClick={() => change(value + step)}
        >
          +
        </button>
      </span>
    </div>
  );
}
