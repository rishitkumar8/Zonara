import type { Answers, Field } from "../api.ts";
import { type Shrink, shrinkInWorker } from "./shrink-in-worker.ts";

// The same limits as zonara/reading.py. The server checks them again.
export const MAX_MB = 4;
export const MAX_PAGES = 20;
// A larger file first loses its pictures in the browser. A phone needs memory for that.
export const MAX_MB_TO_SHRINK = 50;

/** One place in the PDF that gives a value. */
export type Mention = {
  text: string | null;
  page: number;
  value: string | number | boolean | null;
  low: number | null;
  high: number | null;
  could_be: string[];
};

export type FoundField = {
  status: "found" | "not found" | "ambiguous" | "unsupported";
  reading: {
    state: string;
    value: Mention["value"];
    low: number | null;
    high: number | null;
    mentions: Mention[];
  } | null;
  snippets: string[];
  reason: string | null;
};

/** What the API read. The review never changes it. */
export type PlanReading = {
  // One for each page. An API from before this check leaves it out.
  pages?: ("read" | "no_text" | "little_text" | "some_letters" | "blank")[];
  prediction: {
    reader: string;
    pages: number;
    fields: Record<string, FoundField>;
    special_cases: {
      status: FoundField["status"];
      value: string[] | null;
      mentions: { text: string; page: number; case: string | null }[];
    };
  };
  pictures: Record<string, (string | null)[]>;
};

/** What the user says instead. "absent" means that the plan does not give it, or they don't know. */
export type Typed = { value: string; typed: string };
export type Correction = Typed | "absent";
export type Corrections = Record<string, Correction>;

/** The numbers of the pages that look like scans, pictures or drawings without text. */
export function unreadPages({ pages = [] }: PlanReading): number[] {
  return pages.flatMap((state, index) =>
    state === "no_text" || state === "little_text" ? [index + 1] : [],
  );
}

/** The numbers of the pages with words, where some other letters cannot be read. */
export function partlyReadPages({ pages = [] }: PlanReading): number[] {
  return pages.flatMap((state, index) => (state === "some_letters" ? [index + 1] : []));
}

/** "page 2", or "pages 2, 4 and 5". */
export function nameOf(pages: number[]): string {
  if (pages.length === 1) return `page ${pages[0]}`;
  return `pages ${pages.slice(0, -1).join(", ")} and ${pages.at(-1)}`;
}

export const STATES = {
  found: "Found",
  check: "Check this one",
  unclear: "Not clear",
  unreadable: "Not readable",
  missing: "Not found",
  changed: "Changed by you",
  absent: "Left empty by you",
} as const;
export type State = keyof typeof STATES;

export function stateOf(found: FoundField, correction?: Correction): State {
  if (correction) return correction === "absent" ? "absent" : "changed";
  if (found.status === "found") return found.reading?.state === "stated" ? "found" : "check";
  if (found.status === "ambiguous") return "unclear";
  return found.status === "unsupported" ? "unreadable" : "missing";
}

/** The value as the form and the API want it. Empty if there is not exactly one. */
export function toAnswer(value: Mention["value"]): string {
  if (value === null) return "";
  if (typeof value === "boolean") return value ? "yes" : "no";
  return typeof value === "number" ? String(round(value, 4)) : value;
}

/** An answer in words, with its unit. */
export function show(answer: string, field: Field): string {
  if (field.key === "application_date") {
    return new Date(`${answer}T00:00:00Z`).toLocaleDateString("en-US", {
      dateStyle: "long",
      timeZone: "UTC",
    });
  }
  if (field.yesNo) return answer === "yes" ? "Yes" : "No";
  const number = round(Number(answer), 2).toLocaleString("en-US");
  return field.unit ? `${number} ${field.unit}` : number;
}

/** What Zonara read, in words. */
export function showFound({ reading }: FoundField, field: Field): string {
  if (!reading) return "";
  if (reading.low !== null && reading.high !== null) {
    return `${round(reading.low, 2)} to ${show(String(reading.high), field)}`;
  }
  if (reading.value === null) return "";
  // "Not clear" fields have no value here, because Zonara does not choose.
  const about = reading.state === "approximate" ? "About " : "";
  return about + show(toAnswer(reading.value), field);
}

/** The line around a value. The API marks a label with "|", and drawings fill gaps with dots. */
export function tidy(snippet: string): string {
  return snippet
    .replace(/[.…_]{4,}/g, " … ")
    .replace(" | ", ": ")
    .replace(/\s+/g, " ")
    .trim();
}

export function unitsFor(field: Field): string[] {
  if (field.unit === "sq ft") return ["sq ft", "acres"];
  if (field.unit === "ft") return ["ft", "in"];
  return field.unit ? [field.unit] : [];
}

const SQFT_PER_ACRE = 43560;
const NUMBER = /^(\d+|\d{1,3}(,\d{3})+)?(\.\d+)?$/;
const FEET_AND_INCHES = /^(\d+(?:\.\d+)?) ?(?:'|′|’|ft) ?-? ?(\d+(?:\.\d+)?) ?(?:"|″|”|in)$/;

/** Read what the user typed. The limits are the same as in zonara/models.py. */
export function correct(
  field: Field,
  typed: string,
  unit?: string,
): { correction: Correction } | { error: string } {
  const text = typed.trim();
  if (!text) return { error: "Type a value, or choose “Leave this empty”." };
  if (field.yesNo) {
    const known = text === "yes" || text === "no";
    return known ? { correction: { value: text, typed: text } } : { error: "Choose yes or no." };
  }
  if (field.key === "application_date") {
    const day = new Date(`${text}T00:00:00Z`);
    const real = /^\d{4}-\d\d-\d\d$/.test(text) && !Number.isNaN(day.getTime());
    return real && day.toISOString().startsWith(text)
      ? { correction: { value: text, typed: text } }
      : { error: "Enter a full date." };
  }

  const both = field.unit === "ft" ? FEET_AND_INCHES.exec(text) : null;
  if (both && Number(both[2]) >= 12) return { error: "Inches must be below 12, such as 18'-6\"." };
  if (!both && !NUMBER.test(text)) {
    return { error: field.unit === "ft" ? "Enter a number, such as 18.5 or 18'-6\"." : EXAMPLE };
  }
  let number = both ? Number(both[1]) + Number(both[2]) / 12 : Number(text.replaceAll(",", ""));
  if (!both && unit === "in" && field.unit === "ft") number /= 12;
  if (unit === "acres") number *= SQFT_PER_ACRE;

  if (field.from !== undefined) {
    if (!Number.isInteger(number)) return { error: "Enter a whole number." };
    if (number < field.from) return { error: `Enter ${field.from} or more.` };
    if (number > 100) return { error: "Enter 100 or less." };
  }
  if (field.unit === "sq ft" && number <= 0) return { error: "Enter a number above 0." };
  if (number >= 10 ** 8) return { error: "This number is too large." };
  const shown = both || !unit ? text : `${text} ${unit}`;
  return { correction: { value: String(round(number, 4)), typed: shown } };
}

const EXAMPLE = "Enter a number, such as 5.5.";

/** The user picks one of the values that the PDF gives. */
export function choose(mention: Mention): Typed {
  return { value: toAnswer(mention.value), typed: mention.text ?? "" };
}

/** Fill in the form. Anything unclear stays empty, so the check asks for it. */
export function answersFrom({ prediction }: PlanReading, corrections: Corrections): Answers {
  const values: Record<string, string> = {};
  for (const [key, found] of Object.entries(prediction.fields)) {
    const correction = corrections[key];
    if (correction) values[key] = correction === "absent" ? "" : correction.value;
    else values[key] = found.status === "found" ? toAnswer(found.reading?.value ?? null) : "";
  }
  // "None of these apply" stays unticked even if the PDF says so, because it is the user's answer.
  return {
    values,
    specialCases: prediction.special_cases.value ?? [],
    noSpecialCases: false,
  };
}

/** For the form after the review: where does the number in this box come from? */
export function sourceNote(
  key: string,
  answer: string,
  plan: PlanReading,
  corrections: Corrections,
): string {
  const found = plan.prediction.fields[key];
  const [first] = found?.reading?.mentions ?? [];
  if (!first) return answer ? "Typed by you. Not found in the PDF" : "Not found in the PDF";
  const read = `Zonara read “${first.text}” on page ${first.page}`;
  const original = found.status === "found" ? toAnswer(found.reading?.value ?? null) : "";
  if (original && answer === original && !corrections[key]) return `From your PDF. ${read}`;
  if (found.status === "ambiguous") {
    return answer ? "Chosen by you. The PDF was not clear" : "Empty. The PDF was not clear";
  }
  return answer ? `Changed by you. ${read}` : `Empty. ${read}`;
}

/** Check a file before sending it. The server checks everything again. */
export async function problemWith(file: File): Promise<string | null> {
  if (file.size === 0) return "This file is empty. Choose another PDF.";
  if (file.size > MAX_MB_TO_SHRINK * 1024 ** 2) {
    return `This file is larger than ${MAX_MB_TO_SHRINK} MB. Choose a smaller PDF.`;
  }
  const start = new TextDecoder("latin1").decode(await file.slice(0, 1024).arrayBuffer());
  return start.includes("%PDF-")
    ? null
    : "This file is not a PDF. Save your plan as a PDF and try again.";
}

const NOT_READ = "The PDF could not be read. Try again in a minute, or type the numbers instead.";
const TOO_SLOW = "Reading took too long. Try again, or type the numbers instead.";
const NOT_SHRUNK =
  `This file is larger than ${MAX_MB} MB, and your browser could not make it smaller. It may be` +
  " damaged or need a password. Export it again, or type the numbers instead.";
const STILL_LARGE =
  `This file is larger than ${MAX_MB} MB, even without its pictures. Upload only the pages with the` +
  " numbers, or type the numbers instead.";
export const WAIT_SECONDS = 60; // a sleeping free server needs up to a minute

export async function readPlan(
  file: File,
  cancel?: AbortSignal,
  shrink: Shrink = shrinkInWorker,
): Promise<{ plan: PlanReading } | { error: string }> {
  let slow: AbortSignal | undefined;
  try {
    const problem = await problemWith(file);
    if (problem) return { error: problem };
    let sent: Blob = file; // only the contents. The name of the file is not sent
    if (file.size > MAX_MB * 1024 ** 2) {
      const smaller = await shrink(file, cancel);
      if (!smaller) return { error: NOT_SHRUNK };
      if (smaller.size > MAX_MB * 1024 ** 2) return { error: STILL_LARGE };
      sent = smaller;
    }
    slow = AbortSignal.timeout(WAIT_SECONDS * 1000);
    const response = await fetch("/api/plan", {
      method: "POST",
      headers: { "Content-Type": "application/pdf" },
      body: sent,
      signal: cancel ? AbortSignal.any([slow, cancel]) : slow,
    });
    const body = await response.json();
    if (response.ok) return { plan: body };
    // Only our own messages have a "problem". Others could be about the server.
    if (body.problem || response.status === 429) return { error: body.detail };
  } catch {
    // The network failed, the reply was not JSON, or it took too long.
    if (slow?.aborted) return { error: TOO_SLOW };
  }
  return { error: NOT_READ };
}

function round(number: number, digits: number): number {
  return Number(number.toFixed(digits));
}
