"use client";

import { useEffect, useRef, useState } from "react";
import { type Answers, checkProject, type Errors, type Report } from "./api";
import example from "./example.json";
import { ProjectForm } from "./project-form";
import { ReportView } from "./report-view";

const BLANK: Answers = { values: {}, specialCases: [], noSpecialCases: false };

const EXAMPLE: Answers = {
  values: Object.fromEntries(
    Object.entries(example)
      .filter(([key]) => key !== "special_cases")
      .map(([key, value]) => [key, typeof value === "boolean" ? (value ? "yes" : "no") : String(value)]),
  ),
  specialCases: example.special_cases,
  noSpecialCases: example.special_cases.length === 0,
};

export function Checker() {
  const [answers, setAnswers] = useState(BLANK);
  const [errors, setErrors] = useState<Errors>({});
  const [report, setReport] = useState<Report | null>(null);
  const [checking, setChecking] = useState(false);
  const top = useRef<HTMLDivElement>(null);

  // A free host sleeps when idle, so wake the API while the user fills in the form.
  useEffect(() => {
    fetch("/api/health").catch(() => {});
  }, []);

  function showTop() {
    top.current?.focus({ preventScroll: true });
    window.scrollTo(0, 0);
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

  return (
    <div ref={top} tabIndex={-1} className="view">
      {report ? (
        <ReportView report={report} onEdit={edit} />
      ) : (
        <ProjectForm
          answers={answers}
          errors={errors}
          checking={checking}
          onChange={setAnswers}
          onExample={() => {
            setAnswers(EXAMPLE);
            setErrors({});
          }}
          onSubmit={check}
        />
      )}
    </div>
  );
}
