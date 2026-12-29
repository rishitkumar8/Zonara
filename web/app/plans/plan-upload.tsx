import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { MAX_MB, MAX_PAGES, type PlanReading, readPlan } from "./review";

export function PlanUpload({ onRead }: { onRead: (plan: PlanReading) => void }) {
  const [busy, setBusy] = useState(false);
  const [slow, setSlow] = useState(false);
  const [error, setError] = useState("");
  const request = useRef<AbortController | null>(null);
  const input = useRef<HTMLInputElement>(null);

  useEffect(() => () => request.current?.abort(), []);

  useEffect(() => {
    if (!busy) return;
    const timer = setTimeout(() => setSlow(true), 4000);
    return () => {
      clearTimeout(timer);
      setSlow(false);
    };
  }, [busy]);

  async function read(file: File) {
    const controller = new AbortController();
    request.current = controller;
    setBusy(true);
    setError("");
    const outcome = await readPlan(file, controller.signal);
    if (controller.signal.aborted) return;
    setBusy(false);
    if ("plan" in outcome) return onRead(outcome.plan);
    setError(outcome.error);
  }

  function cancel() {
    request.current?.abort();
    setBusy(false);
    input.current?.focus();
  }

  return (
    <>
      <h1>Read the numbers in a plan PDF</h1>
      <p className="intro">
        Zonara looks for sizes, heights and distances in your PDF, and shows you where it found each
        one. You check and correct them before anything else happens.
      </p>
      <fieldset aria-busy={busy}>
        <legend>Choose your plan</legend>
        <div className="field">
          <label htmlFor="pdf">Plan or application (PDF)</label>
          <p id="pdf-help" className="help">
            Up to {MAX_PAGES} pages, without a password. If the file is larger than {MAX_MB} MB, your
            browser first removes its pictures, which Zonara cannot read. Scans and photos do not work
            yet.
          </p>
          <input
            ref={input}
            id="pdf"
            type="file"
            accept="application/pdf,.pdf"
            aria-describedby="pdf-help pdf-error"
            aria-invalid={Boolean(error)}
            disabled={busy}
            onChange={(event) => {
              const file = event.target.files?.[0];
              event.target.value = ""; // lets the user pick the same file again
              if (file) read(file);
            }}
          />
          <p id="pdf-error" role="alert" className="field-error">
            {error}
          </p>
        </div>
        <div role="status">
          {busy && <p className="reading">Reading your PDF…</p>}
          {slow && <p className="help">The free server may be waking up. This can take a minute.</p>}
        </div>
        {busy && (
          <button type="button" onClick={cancel}>
            Cancel
          </button>
        )}
      </fieldset>
      <p className="help">
        Zonara reads the file on its own server, does not save it, and sends it to no AI service. No
        PDF? <Link href="/numbers">Type the numbers instead</Link>.
      </p>
    </>
  );
}
