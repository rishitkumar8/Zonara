import { useState } from "react";
import { type Reading, readPdf } from "../api";

/** Fills in the form from a PDF. The user still confirms every value. */
export function PdfUpload({ onRead }: { onRead: (reading: Reading) => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function read(file: File) {
    setBusy(true);
    setError("");
    const outcome = await readPdf(file);
    setBusy(false);
    if ("reading" in outcome) onRead(outcome.reading);
    else setError(outcome.error);
  }

  return (
    <fieldset disabled={busy}>
      <legend>Start from a PDF</legend>
      <div className="field">
        <label htmlFor="pdf">Your application or plans</label>
        <p id="pdf-help" className="help">
          Optional. Up to 10 pages and 4 MB. An AI service reads the pages, so leave out anything
          private. This replaces the answers below.
        </p>
        <input
          id="pdf"
          type="file"
          accept="application/pdf"
          aria-describedby="pdf-help"
          onChange={(event) => {
            const file = event.target.files?.[0];
            event.target.value = ""; // lets the user pick the same file again
            if (file) read(file);
          }}
        />
      </div>
      <p role="status" className={error ? "field-error" : "help"}>
        {busy ? "Reading your PDF…" : error}
      </p>
    </fieldset>
  );
}
