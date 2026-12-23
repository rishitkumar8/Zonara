import fieldGroups from "./fields.json";

export type Field = { key: string; label: string; unit?: string; help?: string; yesNo?: boolean };
export type FieldGroup = { title: string; fields: Field[] };

export const FIELD_GROUPS: FieldGroup[] = fieldGroups;
export const LABELS: Record<string, string> = Object.fromEntries(
  FIELD_GROUPS.flatMap((group) => group.fields).map((field) => [field.key, field.label]),
);

export type Status = "pass" | "problem found" | "information missing" | "needs a person";

export type Result = {
  rule_id: string;
  name: string;
  status: Status;
  message: string;
  missing_facts: string[];
  actual: number | null;
  limit: number | null;
  fix: string | null;
  section: string;
  quote: string;
  source_url: string;
  rule_confirmed: boolean;
};

export type Report = {
  status: Status;
  message: string;
  results: Result[];
  rules_saved_on: string;
};

/** What the user typed. Everything stays text until the API reads it. */
export type Answers = {
  values: Record<string, string>;
  specialCases: string[];
  noSpecialCases: boolean;
};

/** Messages by field key. "form" holds anything that is not about one field. */
export type Errors = Record<string, string>;

export type Outcome = { report: Report } | { errors: Errors };

/** What the AI found in a PDF. The user confirms it before any check. */
export type Reading = {
  facts: Record<string, { value: string; page: number }>;
  conflicting: string[];
  special_cases: string[] | null;
};

type ApiError = {
  type: string;
  loc: (string | number)[];
  msg: string;
  ctx?: { gt?: number; ge?: number; le?: number };
};

export const NO_ANSWER =
  "The checker did not answer. Your numbers are still here, so please try again in a minute.";

export function checkProject(answers: Answers): Promise<Outcome> {
  return checkFacts(toFacts(answers));
}

export async function checkFacts(facts: object, signal?: AbortSignal): Promise<Outcome> {
  try {
    const response = await fetch("/api/check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(facts),
      signal,
    });
    if (response.ok) return { report: await response.json() };
    if (response.status === 422) return { errors: toErrors((await response.json()).detail) };
  } catch {
    // The network failed or the reply was not JSON. Both get the message below.
  }
  return { errors: { form: NO_ANSWER } };
}

export async function readPdf(file: File): Promise<{ reading: Reading } | { error: string }> {
  try {
    const response = await fetch("/api/read", {
      method: "POST",
      headers: { "Content-Type": "application/pdf" },
      body: file,
    });
    if (response.ok) return { reading: await response.json() };
    if (response.status === 422) return { error: (await response.json()).detail };
  } catch {
    // Same as above.
  }
  return { error: "The PDF could not be read. Try again, or type the numbers instead." };
}

/** Put the values from a PDF into the form. */
export function toAnswers({ facts, special_cases }: Reading): Answers {
  const values = Object.fromEntries(
    Object.entries(facts).map(([key, { value }]) => [
      key,
      key === "rear_on_alley" ? (YES_NO[value.toLowerCase()] ?? "") : value,
    ]),
  );
  return {
    values,
    specialCases: special_cases ?? [],
    noSpecialCases: special_cases?.length === 0,
  };
}

const YES_NO: Record<string, string> = { true: "yes", yes: "yes", false: "no", no: "no" };

/** Leave blank answers out, so the API reports them as missing. */
function toFacts({ values, specialCases, noSpecialCases }: Answers) {
  const project: Record<string, unknown> = {};
  for (const [key, value] of Object.entries(values)) {
    const text = key === "application_date" ? value : value.replaceAll(",", "").trim();
    if (text) project[key] = key === "rear_on_alley" ? text === "yes" : text;
  }
  if (noSpecialCases || specialCases.length > 0) project.special_cases = specialCases;
  return project;
}

function toErrors(detail: string | ApiError[]): Errors {
  if (typeof detail === "string") return { form: detail };
  const errors: Errors = {};
  for (const error of detail) {
    const key = String(error.loc[1] ?? "form");
    errors[key] ??= explain(error);
  }
  return errors;
}

function explain({ type, msg, ctx }: ApiError): string {
  if (type === "decimal_parsing" || type === "finite_number") return "Enter a number, such as 5.5.";
  if (type.startsWith("int_")) return "Enter a whole number.";
  if (type.startsWith("decimal_")) return "Enter a shorter number, with up to 4 decimal places.";
  if (type === "greater_than") return `Enter a number above ${ctx?.gt}.`;
  if (type === "greater_than_equal") return `Enter ${ctx?.ge} or more.`;
  if (type === "less_than_equal") return `Enter ${ctx?.le} or less.`;
  if (type.startsWith("date_")) return "Enter a full date.";
  return msg.replace("Value error, ", "");
}
