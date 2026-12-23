"use client";

import { useEffect, useRef, useState } from "react";
import {
  type Answers,
  checkProject,
  type Errors,
  type Reading,
  type Report,
  toAnswers,
} from "../api";
import example from "../example.json";
import { ProjectForm } from "./project-form";
import { ReportView } from "./report-view";

const BLANK: Answers = { values: {}, specialCases: [], noSpecialCases: false };

const EXAMPLE: Answers = {
  values: Object.fromEntries(
    Object.entries(example)
      .filter(([key]) => key !== "special_cases")
      .map(([key, value]) => [
        key,
        typeof value === "boolean" ? (value ? "yes" : "no") : String(value),
      ]),
  ),
  specialCases: example.special_cases,
  noSpecialCases: example.special_cases.length === 0,
};

export function Checker() {
  const [answers, setAnswers] = useState(BLANK);
  const [errors, setErrors] = useState<Errors>({});
  const [report, setReport] = useState<Report | null>(null);
  const [checking, setChecking] = useState(false);
  const [canReadPdf, setCanReadPdf] = useState(false);
  const [reading, setReading] = useState<Reading | null>(null);
  const top = useRef<HTMLDivElement>(null);

  // A free host sleeps when idle, so wake the API while the user fills in the form.
  useEffect(() => {
    fetch("/api/features")
      .then((response) => response.json())
      .then((features) => setCanReadPdf(features.pdf_reading === true))
      .catch(() => {});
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
          canReadPdf={canReadPdf}
          reading={reading}
          onChange={setAnswers}
          onExample={() => {
            setAnswers(EXAMPLE);
            setReading(null);
            setErrors({});
          }}
          onRead={(result) => {
            setAnswers(toAnswers(result));
            setReading(result);
            setErrors({});
          }}
          onSubmit={check}
        />
      )}
    </div>
  );
}
