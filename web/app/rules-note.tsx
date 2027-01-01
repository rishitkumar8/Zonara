import checked from "./rules-checked.json";

/** Says where the limits come from, and how far they were checked. */
export function RulesNote() {
  return (
    <>
      The limits come from Seattle Ordinance {checked.ordinance}. We searched later ordinances in
      the city’s archive up to {formatDate(checked.searchedUntil)}, and found no change to the
      limits. One ordinance was missing there, and newer ones are not checked. Nobody has compared
      the limits with the city’s online code yet, so they may be out of date.
    </>
  );
}

function formatDate(day: string) {
  return new Date(`${day}T00:00:00Z`).toLocaleDateString("en-US", {
    dateStyle: "long",
    timeZone: "UTC",
  });
}
