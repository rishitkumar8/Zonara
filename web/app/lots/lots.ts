export type Match = { id: number; address: string; zip: string | null; exact: boolean };

export type Matches = {
  searched: string;
  /** An apartment or unit, which has no lot of its own in this list. */
  left_out: string | null;
  matches: Match[];
  more: boolean;
  outside: boolean;
  not_in_use: boolean;
};

/** In feet from the lower left of the drawing. */
export type Point = [number, number];
/** An outline, followed by its holes. */
export type Part = Point[][];

export type Lot = {
  pin: string;
  address: string;
  listed_as: string | null;
  parts: Part[];
  neighbors: Part[];
  size: Point;
  place: Point;
  area_sqft: number;
  recorded_sqft: number | null;
  same_as_city_site: boolean | null;
  /** False if King County's newer map draws the lot differently. Null if that is not known. */
  same_as_county: boolean | null;
  latitude: number;
  longitude: number;
};

export type LotAnswer = { lot: Lot | null; choices: { pin: string; listed_as: string | null }[] };

export type Outcome<T> = { answer: T } | { error: string };

export const NO_ANSWER = "Zonara did not answer. Please try again in a minute.";

export const searchAddresses = (text: string, signal: AbortSignal) =>
  ask<Matches>("/api/addresses", { text }, signal);

export const findLot = (address_id: number, pin: string | undefined, signal: AbortSignal) =>
  ask<LotAnswer>("/api/lot", { address_id, pin }, signal);

/** Sent as a body, so that the address does not become part of a web address. */
async function ask<T>(path: string, question: object, signal: AbortSignal): Promise<Outcome<T>> {
  try {
    const response = await fetch(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(question),
      signal,
    });
    const reply = await response.json();
    if (response.ok) return { answer: reply };
    if (typeof reply.detail === "string") return { error: reply.detail };
  } catch {
    // The network failed or the reply was not JSON. Both get the message below.
  }
  return { error: NO_ANSWER };
}

/** What to say when the list is empty. */
export function whyNothing({ outside, not_in_use }: Matches): string {
  if (not_in_use) return "The city lists this address as no longer in use.";
  if (outside) return "This address looks like it is outside Seattle. Zonara only covers Seattle.";
  return "The city's list has no address like this. Check the number and the street name.";
}

/** An SVG path. In the data y grows to the north, and on the screen it grows downwards. */
export function toPath(parts: Part[], height: number): string {
  return parts
    .flat()
    .map((ring) => `M${ring.map(([x, y]) => `${x} ${round(height - y)}`).join("L")}Z`)
    .join("");
}

/** A round number of feet that is at most a quarter of the drawing. */
export function scaleLength(width: number): number {
  const most = width / 4;
  const ten = 10 ** Math.floor(Math.log10(most));
  return ([5, 2, 1].find((step) => step * ten <= most) ?? 1) * ten;
}

const round = (value: number) => Math.round(value * 10) / 10;
