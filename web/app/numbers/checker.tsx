"use client";

import { useEffect, useRef, useState } from "react";
import { type Answers, checkProject, type Errors, type Report } from "../api";
import exampleProject from "../example.json";
import { answersFrom, type Corrections, type PlanReading, sourceNote } from "../plans/review";
import { PlanReview } from "../plans/plan-review";
import { PlanUpload } from "../plans/plan-upload";
import { ProjectForm } from "./project-form";
import { ReportView } from "./report-view";

const BLANK: Answers = { values: {}, specialCases: [], noSpecialCases: false };

const EXAMPLE: Answers = {
  values: Object.fromEntries(
    Object.entries(exampleProject)
      .filter(([key]) => key !== "special_cases")
      .map(([key, value]) => [
        key,
        typeof value === "boolean" ? (value ? "yes" : "no") : String(value),
      ]),
  ),
  specialCases: exampleProject.special_cases,
  noSpecialCases: exampleProject.special_cases.length === 0,
};

/** The steps are: upload a PDF, review what was found, answer the rest, and read the report. */
export function Checker({ startWithPdf = false }: { startWithPdf?: boolean }) {
  const [answers, setAnswers] = useState(BLANK);
  const [errors, setErrors] = useState<Errors>({});
  const [report, setReport] = useState<Report | null>(null);
  const [checking, setChecking] = useState(false);
  const [plan, setPlan] = useState<PlanReading | null>(null);
  // Kept apart from the plan, so that what Zonara read never changes.
  const [corrections, setCorrections] = useState<Corrections>({});
  const [reviewed, setReviewed] = useState(false);
  // The example says that no special case applies. That answer is not about the user's own lot.
  const [example, setExample] = useState(false);
  const top = useRef<HTMLDivElement>(null);

  // A free host sleeps when idle, so wake the API while the user fills in the form.
  useEffect(() => {
    fetch("/api/health").catch(() => {});
  }, []);

  function showTop() {
    top.current?.focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }

  function change(next: Answers) {
    const typed = next.values !== answers.values;
    setAnswers(example && typed ? { ...next, noSpecialCases: false } : next);
    setExample(false);
  }

  async function check() {
    setChecking(true);
    const outcome = await checkProject(answers);
    setChecking(false);
    if ("report" in outcome) {
      setErrors({});
      setReport(outcome.report);
      showTop();
    } else {
      setErrors(outcome.errors);
    }
  }

  function edit() {
    setReport(null);
    showTop();
  }

  if (startWithPdf && !(plan && reviewed)) {
    return (
      <div ref={top} tabIndex={-1} className="view">
        {plan ? (
          <PlanReview
            plan={plan}
            corrections={corrections}
            onCorrect={setCorrections}
            onRestart={() => {
              setPlan(null);
              setCorrections({});
              showTop();
            }}
            onDone={() => {
              setAnswers(answersFrom(plan, corrections));
              setErrors({});
              setReviewed(true);
              showTop();
            }}
          />
        ) : (
          <PlanUpload
            onRead={(result) => {
              setPlan(result);
              showTop();
            }}
          />
        )}
      </div>
    );
  }

  return (
    <div ref={top} tabIndex={-1} className="view">
      {report ? (
        <ReportView report={report} onEdit={edit} />
      ) : (
        <ProjectForm
          answers={answers}
          errors={errors}
          checking={checking}
          noteFor={
            plan ? (key) => sourceNote(key, answers.values[key] ?? "", plan, corrections) : undefined
          }
          onChange={change}
          onExample={() => {
            setAnswers(EXAMPLE);
            setExample(true);
            setPlan(null);
            setErrors({});
          }}
          onSubmit={check}
        />
      )}
    </div>
  );
}
