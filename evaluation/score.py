"""Compare what a plan reader finds with the known answers.

    python -m evaluation.score                      # the 20 practice PDFs
    python -m evaluation.score --split validation   # while building a reader
    python -m evaluation.score --reader trained --split validation

It writes predictions.jsonl, results.json and report.md. docs/baseline.md explains the numbers.
"""

import argparse
import hashlib
import json
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from zonara import pattern_reader, trained_reader
from zonara.plan_schema import FIELDS, Document, Mention, Reading, State
from zonara.prediction import FieldPrediction, Prediction, Status

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data" / "plans"
READER_FILES = (
    "pdf_text.py",
    "candidates.py",
    "drawing_details.py",
    "pattern_reader.py",
    "plan_schema.py",
)
MODEL_FILES = (*READER_FILES, "trained_reader.py", "plan_model.json")

HAS_ANSWER = (State.STATED, State.APPROXIMATE, State.RANGE)
UNCLEAR = (State.CONFLICTING, State.AMBIGUOUS)

# Every field of every document gets one of these results.
CORRECT = "correct value"
WRONG = "wrong value"
MISSED = "missed"  # the page gives the value, and the reader says not found or unsupported
DOUBTED = "called ambiguous"  # the page gives one value, and the reader says it is unclear
ABSENT = "correctly not found"
INVENTED = "false value"  # a value for a field that the document does not give
FALSE_ALARM = "false alarm"  # no value, but the reader says that something is there
FLAGGED = "correctly unclear"  # conflicting, vague or unreadable, and the reader says so
CHOSE = "chose anyway"  # the document is unclear, and the reader gives one value
UNNOTICED = "unclear not noticed"  # the document is unclear, and the reader says not found

GOOD = (CORRECT, ABSENT, FLAGGED)
GAVE_A_VALUE = (CORRECT, WRONG, INVENTED, CHOSE)


@dataclass(frozen=True)
class Row:
    """One field of one document."""

    document: str
    layout: str
    field: str
    result: str
    exact: bool  # the copied words are the same too
    truth: str
    predicted: str
    status: str
    evidence: list[str]
    size_of_error: float  # how far off a wrong number is, as a part of the right one


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load(folder: Path) -> list[Document]:
    """Read the known answers, after checking that no PDF or answer has changed."""
    if not (folder / "answers.jsonl").exists():
        sys.exit(f"{folder} is missing. Run: python -m dataset.make")
    lines = (folder / "answers.jsonl").read_text(encoding="utf-8").splitlines()
    documents = [Document.model_validate_json(line) for line in lines]
    sums = {}
    for line in (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        sums[name] = digest
    if set(sums) != {f"{document.id}.pdf" for document in documents}:
        sys.exit("The PDFs and the answers are not the same documents.")
    for name, digest in sums.items():
        if sha256((folder / "pdfs" / name).read_bytes()) != digest:
            sys.exit(f"{name} has changed since the dataset was made.")
    return documents


def compare(document: Document, prediction: Prediction) -> list[Row]:
    return [
        _compare_field(document, name, truth, prediction.fields[name])
        for name, truth in document.fields.items()
    ]


def _compare_field(document: Document, name: str, truth: Reading, found: FieldPrediction) -> Row:
    same = found.reading is not None and _same_value(truth, found.reading)
    says = found.status
    if truth.state in HAS_ANSWER:
        result = {
            Status.FOUND: CORRECT if same else WRONG,
            Status.AMBIGUOUS: DOUBTED,
        }.get(says, MISSED)
    elif truth.state == State.ABSENT:
        result = {Status.NOT_FOUND: ABSENT, Status.FOUND: INVENTED}.get(says, FALSE_ALARM)
    else:
        expected = Status.UNSUPPORTED if truth.state == State.ILLEGIBLE else Status.AMBIGUOUS
        result = {expected: FLAGGED, Status.FOUND: CHOSE}.get(says, UNNOTICED)
    mentions = found.reading.mentions if found.reading else []
    return Row(
        document=document.id,
        layout=document.layout,
        field=name,
        result=result,
        exact=result == CORRECT and _same_words(truth.mentions, mentions),
        truth=describe(truth),
        predicted=describe(found.reading) if found.reading else (found.reason or ""),
        status=says.value,
        evidence=[f"p. {m.page}: {s}" for m, s in zip(mentions, found.snippets, strict=True)],
        size_of_error=_size_of_error(truth, found.reading) if result == WRONG else 0,
    )


def _same_value(truth: Reading, found: Reading) -> bool:
    """The same amount after changing units, such as 18'-6" and 18.5 ft."""
    pairs = [(truth.value, found.value), (truth.low, found.low), (truth.high, found.high)]
    for one, other in pairs:
        if isinstance(one, float | int) and isinstance(other, float | int):
            if abs(one - other) > 1e-6:
                return False
        elif one != other:
            return False
    return True


def _same_words(truth: list[Mention], found: list[Mention]) -> bool:
    """Is every copied text one of the known texts on that page? A final period does not count."""
    known = {(m.page, _plain(m.text)) for m in truth}
    return all((m.page, _plain(m.text)) in known for m in found)


def _plain(text: str | None) -> str:
    return " ".join((text or "").split()).rstrip(".")


def _size_of_error(truth: Reading, found: Reading | None) -> float:
    def middle(reading):
        return reading.value if reading.low is None else (reading.low + reading.high) / 2

    if found is None or not isinstance(middle(truth), float | int):
        return 0.0  # such as a date
    return abs(middle(found) - middle(truth)) / max(abs(middle(truth)), 1)


def describe(reading: Reading) -> str:
    """A value in words, with the text from the page in quotes."""
    if reading.state == State.ABSENT:
        return "not in the document"
    if reading.state == State.ILLEGIBLE:
        return "there, but unreadable"
    words = " and ".join(dict.fromkeys(f"“{m.text}”" for m in reading.mentions))
    if reading.state in UNCLEAR:
        return f"{reading.state.value}: {words}"
    value = f"{reading.low} to {reading.high}" if reading.low is not None else str(reading.value)
    return f"{value} from {words}"


# Numbers


def ratio(part: int, whole: int) -> dict:
    return {"count": part, "of": whole, "share": round(part / whole, 4) if whole else None}


def measure(rows: list[Row]) -> dict:
    count = {name: sum(row.result == name for row in rows) for name in ALL_RESULTS}
    known = count[CORRECT] + count[WRONG] + count[MISSED] + count[DOUBTED]
    given = sum(count[name] for name in GAVE_A_VALUE)
    absent = count[ABSENT] + count[INVENTED] + count[FALSE_ALARM]
    unclear = count[FLAGGED] + count[CHOSE] + count[UNNOTICED]
    exact = sum(row.exact for row in rows)
    return {
        "right_result": ratio(sum(count[name] for name in GOOD), len(rows)),
        "exact_match": ratio(exact, known),
        "same_value": ratio(count[CORRECT], known),
        "precision": ratio(count[CORRECT], given),
        "recall": ratio(count[CORRECT], known),
        "f1": round(2 * count[CORRECT] / (known + given), 4) if known + given else None,
        "missing_field_detection": ratio(count[ABSENT], absent),
        "false_values": ratio(count[INVENTED], absent),
        "unclear_fields_flagged": ratio(count[FLAGGED], unclear),
        "said_ambiguous": sum(row.status == Status.AMBIGUOUS for row in rows),
        "results": {name: number for name, number in count.items() if number},
    }


ALL_RESULTS = (
    CORRECT, WRONG, MISSED, DOUBTED, ABSENT, INVENTED, FALSE_ALARM, FLAGGED, CHOSE, UNNOTICED,
)  # fmt: skip


def summarize(
    documents: list[Document],
    predictions: list[Prediction],
    rows: list[Row],
    split: str,
    files: tuple[str, ...] = READER_FILES,
) -> dict:
    failed = {d.id: p.failed for d, p in zip(documents, predictions, strict=True) if p.failed}
    cases = {
        d.id: p.special_cases.value == d.special_cases.value
        and (p.special_cases.status == Status.FOUND) == (d.special_cases.state == "stated")
        for d, p in zip(documents, predictions, strict=True)
    }
    readable = [row for row in rows if row.document not in failed]
    layouts = sorted({row.layout for row in rows})
    return {
        "reader": predictions[0].reader,
        "reader_sha256": sha256(b"".join((ROOT / "zonara" / name).read_bytes() for name in files)),
        "split": split,
        "documents": len(documents),
        "failed_pdfs": failed,
        "all": measure(rows),
        "without_failed_pdfs": measure(readable),
        "special_cases": ratio(sum(cases.values()), len(cases)),
        "by_field": {f: measure([row for row in rows if row.field == f]) for f in FIELDS},
        "by_document": {
            d.id: {
                "layout": d.layout,
                "conditions": d.conditions,
                "special_cases_right": cases[d.id],
                **measure([row for row in rows if row.document == d.id]),
            }
            for d in documents
        },
        "by_layout": {k: measure([row for row in rows if row.layout == k]) for k in layouts},
    }


# The worst mistakes come first. A wrong value that looks certain does the most harm, because a
# person may not check it. Saying "not found" only costs them some typing.
LONGEST_LIST = 200  # mistakes in a report. predictions.jsonl has everything
HARM = (WRONG, INVENTED, CHOSE, DOUBTED, FALSE_ALARM, MISSED, UNNOTICED)


def worst_first(rows: list[Row]) -> list[Row]:
    mistakes = [row for row in rows if row.result in HARM]
    return sorted(
        mistakes,
        key=lambda row: (
            HARM.index(row.result),
            -row.size_of_error,
            row.document,
            list(FIELDS).index(row.field),
        ),
    )


# The report


def percent(share: dict) -> str:
    if not share["of"]:
        return "–"
    return f"{100 * share['share']:.1f}% ({share['count']}/{share['of']})"


def table(titles: list[str], lines: list[list[object]]) -> list[str]:
    def line(cells):
        return "| " + " | ".join(str(cell).replace("|", "\\|") for cell in cells) + " |"

    return [line(titles), line(["---"] * len(titles)), *map(line, lines), ""]


def report(results: dict, rows: list[Row], command: str = "python -m evaluation.score") -> str:
    everything, readable = results["all"], results["without_failed_pdfs"]
    failed = results["failed_pdfs"]
    mistakes = [row for row in worst_first(rows) if row.document not in failed]
    hidden = len(mistakes) - LONGEST_LIST
    measures = [
        ("Right result, all fields", "right_result"),
        ("Same words and value", "exact_match"),
        ("Same value after changing units", "same_value"),
        ("Precision", "precision"),
        ("Recall", "recall"),
        ("Missing fields recognised", "missing_field_detection"),
        ("False values", "false_values"),
        ("Unclear fields flagged", "unclear_fields_flagged"),
    ]
    text = [
        f"# Score of “{results['reader']}” on {results['split']}",
        "",
        f"Made by `{command}`. Do not edit it.",
        "[docs/baseline.md](../../../docs/baseline.md) explains every number.",
        "",
        "The unit is one field of one document. All documents are made up.",
        "",
        *table(
            ["Measure", f"All {results['documents']} PDFs", "Without failed PDFs"],
            [[name, percent(everything[key]), percent(readable[key])] for name, key in measures]
            + [["F1", _f1(everything), _f1(readable)]]
            + [["Said ambiguous", everything["said_ambiguous"], readable["said_ambiguous"]]],
        ),
        f"Special cases right: {percent(results['special_cases'])}.",
        "",
        f"Failed PDFs: {len(failed)}.",
        *[f"- {name}: {reason}" for name, reason in failed.items()],
        "",
        "## By field",
        "",
        *table(
            ["Field", "Right result", "Same words", "Same value", "Precision", "F1", "Mistakes"],
            [
                [f"`{name}`", percent(m["right_result"]), percent(m["exact_match"]),
                 percent(m["same_value"]), percent(m["precision"]), _f1(m), _mistakes(m)]
                for name, m in results["by_field"].items()
            ],
        ),
        "## By document",
        "",
        *table(
            ["PDF", "Layout", "Harder because of", "Right result", "Same value", "Mistakes"],
            [
                [name, m["layout"], ", ".join(m["conditions"]) or "–", percent(m["right_result"]),
                 percent(m["same_value"]), _mistakes(m)]
                for name, m in results["by_document"].items()
            ],
        ),
        "## Every mistake, worst first",
        "",
        "Fields of a failed PDF are left out here.",
        "",
        *table(
            ["PDF", "Field", "Result", "Right answer", "Reader", "Evidence"],
            [
                [r.document, f"`{r.field}`", r.result, r.truth, f"{r.status}: {r.predicted}",
                 re.sub(r"\.{4,}", "…", " / ".join(r.evidence)) or "–"]
                for r in mistakes[:LONGEST_LIST]
            ],
        ),
        *([f"And {hidden} more."] if hidden > 0 else []),
    ]  # fmt: skip
    return "\n".join(text).rstrip() + "\n"


def _f1(measures: dict) -> str:
    return "–" if measures["f1"] is None else f"{measures['f1']:.3f}"


def _mistakes(measures: dict) -> str:
    found = [f"{n} {name}" for name, n in measures["results"].items() if name not in GOOD]
    return ", ".join(found) or "none"


def score(
    split: str,
    folder: Path,
    read: Callable[[bytes], Prediction],
    files: tuple[str, ...] = READER_FILES,
) -> tuple[list[Prediction], dict, list[Row]]:
    documents = load(folder)
    predictions = [read((folder / "pdfs" / f"{d.id}.pdf").read_bytes()) for d in documents]
    rows = [r for d, p in zip(documents, predictions, strict=True) for r in compare(d, p)]
    results = summarize(documents, predictions, rows, split, files)
    results["answers_sha256"] = sha256((folder / "answers.jsonl").read_bytes())
    return predictions, results, rows


READERS = {
    "patterns": ("baseline", pattern_reader.read_pdf, READER_FILES),
    "trained": ("trained", trained_reader.read_pdf, MODEL_FILES),
}


def main(arguments: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Score a plan reader against known answers.")
    parser.add_argument("--reader", choices=tuple(READERS), default="patterns")
    parser.add_argument("--split", choices=("practice", "validation", "train"), default="practice")
    parser.add_argument("--out", type=Path, help="default: evaluation/<reader>/<split>")
    options = parser.parse_args(arguments)
    name, read, files = READERS[options.reader]
    out = options.out or ROOT / "evaluation" / name / options.split
    command = "python -m evaluation.score"
    if options.reader != "patterns":
        command += f" --reader {options.reader}"
    if options.split != "practice":
        command += f" --split {options.split}"
    predictions, results, rows = score(options.split, DATA / options.split, read, files)
    out.mkdir(parents=True, exist_ok=True)
    ids = list(results["by_document"])
    lines = [
        json.dumps({"id": name, **prediction.model_dump(mode="json")}, ensure_ascii=False)
        for name, prediction in zip(ids, predictions, strict=True)
    ]
    (out / "predictions.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    text = json.dumps(results, indent=2, ensure_ascii=False) + "\n"
    (out / "results.json").write_text(text, encoding="utf-8")
    (out / "report.md").write_text(report(results, rows, command), encoding="utf-8")
    everything = results["all"]
    print(f"{results['documents']} PDFs, {len(results['failed_pdfs'])} could not be read")
    for name in ("right_result", "exact_match", "same_value", "precision"):
        print(f"{name.replace('_', ' ')}: {percent(everything[name])}")
    print(f"Written to {out}")


if __name__ == "__main__":
    main()
