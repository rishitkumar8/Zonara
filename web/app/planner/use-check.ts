import { useCallback, useEffect, useState } from "react";
import { checkFacts, type Report } from "../api";
import { type Design, SAMPLE, toProject } from "./design";
import sampleReport from "./sample-report.json";

type State = { key: string; report: Report; failed: boolean };

const WAIT = 120; // milliseconds after the last change

const keyOf = (design: Design) => JSON.stringify(toProject(design));

/**
 * Check the drawing each time it changes. The report for the sample drawing is saved with the
 * site, so the first view is complete even while the free API server is asleep.
 */
export function useCheck(design: Design) {
  const key = keyOf(design);
  const [state, setState] = useState<State>(() => ({
    key: keyOf(SAMPLE),
    report: sampleReport as Report,
    failed: false,
  }));
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    if (state.key === key && !state.failed) return;
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      const outcome = await checkFacts(JSON.parse(key), controller.signal);
      if (controller.signal.aborted) return;
      setState((previous) =>
        "report" in outcome
          ? { key, report: outcome.report, failed: false }
          : { ...previous, key, failed: true },
      );
    }, WAIT);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
    // A failed check is only repeated when the drawing changes or the user asks.
  }, [key, attempt]);

  return {
    report: state.report,
    checking: state.key !== key,
    failed: state.failed && state.key === key,
    retry: useCallback(() => {
      setState((previous) => ({ ...previous, key: "" }));
      setAttempt((n) => n + 1);
    }, []),
  };
}
