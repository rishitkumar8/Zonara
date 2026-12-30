import checked from "./rules-checked.json";

/** Says where the limits come from, and how far they were checked. */
export function RulesNote() {
  return (
    <>
      The limits come from Seattle Ordinance {checked.ordinance}. We found no change to them in the
      ordinances that the city passed up to {formatDate(checked.noChangeUntil)}. Nobody has compared
      them with the city’s online code yet.
    </>
  );
}

function formatDate(day: string) {
  return new Date(`${day}T00:00:00Z`).toLocaleDateString("en-US", {
    dateStyle: "long",
    timeZone: "UTC",
  });
}
