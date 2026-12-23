"""Check the made-up applications. Prints each check, and fails if anything is wrong.

python -m dataset.validate
"""

import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import pypdfium2 as pdfium

from zonara.models import Project
from zonara.plan_schema import FIELDS, Document, State, convert

from .layouts import FAMILIES
from .leaks import (
    TEST_FINGERPRINTS,
    document_key,
    fingerprint,
    line_patterns,
    page_texts,
    project_key,
)
from .make import COUNTS, MANIFEST, OUTPUT, PREFIX, sha256, summary
from .wording import STREETS, WORDING

STREET_WORDS = r"(?:Street|St|Avenue|Ave|Road|Rd|Lane|Ln|Way|Place|Pl|Drive|Dr|Court|Ct)"
ADDRESS = re.compile(rf"\b\d+ ((?:[A-Z][a-z]+ )+{STREET_WORDS})\b")
PHONE = re.compile(r"\(?\d{3}\)?[ -]\d{3}-\d{4}")
PARCEL = re.compile(r"\b\d{6}-\d{4}\b")


@dataclass
class Split:
    name: str
    folder: Path
    documents: list[Document] = field(default_factory=list)
    texts: dict[str, list[str]] = field(default_factory=dict)


def load(name: str, folder: Path) -> Split:
    """Reading each line checks the required fields, the types and that each state makes sense."""
    split = Split(name, folder)
    for line in (folder / "answers.jsonl").read_text(encoding="utf-8").splitlines():
        split.documents.append(Document.model_validate_json(line))
    for document in split.documents:
        path = folder / "pdfs" / f"{document.id}.pdf"
        split.texts[document.id] = page_texts(path) if path.exists() else []
    return split


def check_ids(split: Split, count: int) -> list[str]:
    ids = [document.id for document in split.documents]
    expected = [f"{PREFIX[split.name]}-{number:04d}" for number in range(1, count + 1)]
    files = sorted(path.stem for path in (split.folder / "pdfs").glob("*.pdf"))
    problems = []
    if ids != expected:
        problems.append(f"{len(ids)} records, {len(set(ids))} unique, expected {count}")
    if files != expected:
        problems.append(f"{len(files)} PDFs do not match the {count} expected IDs")
    sums = [line.split()[0] for line in (split.folder / "SHA256SUMS").read_text().splitlines()]
    if len(set(sums)) != len(sums):
        problems.append("two PDFs are identical")
    problems += [f"{d.id} says split {d.split}" for d in split.documents if d.split != split.name]
    return problems


def check_pdfs_match_answers(split: Split) -> list[str]:
    """Every answer must be in its box on its page, and nothing readable may be behind a smudge."""
    problems = []
    for document in split.documents:
        pdf = pdfium.PdfDocument((split.folder / "pdfs" / f"{document.id}.pdf").read_bytes())
        if pdf.get_metadata_value("Title") != document.id:
            problems.append(f"{document.id}: the PDF belongs to another record")
        if len(pdf) != document.pages:
            problems.append(f"{document.id}: {len(pdf)} pages, the record says {document.pages}")
        if document.text_layer != bool("".join(split.texts[document.id]).strip()):
            problems.append(f"{document.id}: text_layer is wrong")
        mentions = {id(m): m for r in document.fields.values() for m in r.mentions}.values()
        both: list = [*mentions, *document.special_cases.mentions]
        for mention in both:
            page = pdf[mention.page - 1]
            width, height = page.get_size()
            if not mention.boxes or not all(
                0 < left < right < width and 0 < bottom < top < height
                for left, bottom, right, top in mention.boxes
            ):
                problems.append(f"{document.id}: {mention.text!r} is not on the page")
            elif document.text_layer:
                text = page.get_textpage()
                found = "".join(
                    text.get_text_bounded(left - 1, bottom - 1, right + 1, top + 1)
                    for left, bottom, right, top in mention.boxes
                )
                if _squash(mention.text or "") not in _squash(found):
                    problems.append(f"{document.id}: {mention.text!r} is not in its box")
                if mention.text is None and re.search(r"[\d]", found):
                    problems.append(f"{document.id}: a smudged value can still be read")
        pdf.close()
    return problems


def _squash(text: str) -> str:
    return "".join(text.split())


def check_values(split: Split) -> list[str]:
    """Convert the words on the page again, and check units and plausible sizes."""
    problems = []
    for document in split.documents:
        for name, reading in document.fields.items():
            spec = FIELDS[name]
            for mention in reading.mentions:
                if mention.text is None:
                    continue
                again = convert(spec.kind, mention.text)
                if any(
                    getattr(again, key) != getattr(mention, key) for key in type(again).model_fields
                ):
                    problems.append(f"{document.id}: {mention.text!r} was converted differently")
                if spec.written_units and mention.written_unit not in spec.written_units:
                    problems.append(f"{document.id}: {name} uses {mention.written_unit}")
                for number in (mention.value, mention.low, mention.high):
                    if number is not None and spec.low is not None and not mention.could_be:
                        if not spec.low <= number <= spec.high:
                            problems.append(f"{document.id}: {name} of {number} is not plausible")
            if reading.state == State.AMBIGUOUS and len(reading.mentions[0].could_be) < 2:
                problems.append(f"{document.id}: {name} is not really ambiguous")
        try:
            Project(**document.project_facts())
        except ValueError as error:
            problems.append(f"{document.id}: not a valid project: {error}")
    return problems


def check_variety(split: Split) -> list[str]:
    layouts = Counter(document.layout for document in split.documents)
    problems = [] if set(layouts) == set(FAMILIES[split.name]) else [f"layouts are {layouts}"]
    states = Counter(r.state for d in split.documents for r in d.fields.values())
    problems += [f"no field is {state.value}" for state in State if not states[state]]
    if len({document.pages for document in split.documents}) < 2:
        problems.append("every document has the same number of pages")
    if all(document.text_layer for document in split.documents):
        problems.append("no document is a scan")
    return problems


def check_no_personal_data(split: Split) -> list[str]:
    problems = []
    for doc_id, pages in split.texts.items():
        text = " ".join(" ".join(pages).split())
        problems += [f"{doc_id}: street {s}" for s in ADDRESS.findall(text) if s not in STREETS]
        problems += [f"{doc_id}: phone {p}" for p in PHONE.findall(text) if "555-01" not in p]
        problems += [f"{doc_id}: parcel {p}" for p in PARCEL.findall(text) if p[:6] != "000000"]
        problems += [f"{doc_id}: email or link" for _ in re.findall(r"\S@\S|https?:", text)]
        if (
            pages
            and any(pages)
            and not all(WORDING[split.name].notice in " ".join(page.split()) for page in pages)
        ):
            problems.append(f"{doc_id}: a page does not say that it is made up")
    return problems


def check_no_leaks(splits: list[Split]) -> list[str]:
    """No document, project, layout or line of wording may be in two splits, or in the test."""
    test = json.loads(TEST_FINGERPRINTS.read_text(encoding="utf-8"))
    problems = []
    seen = {
        "document": dict.fromkeys(test["documents"], "test"),
        "project": dict.fromkeys(test["projects"], "test"),
        "layout": dict.fromkeys(test["layouts"], "test"),
        "line": dict.fromkeys(test["lines"], "test"),
    }

    def add(kind, key, split, name, within_split=False):
        other = seen[kind].setdefault(key, split)
        if other != split or within_split:
            problems.append(f"{kind} {name} is in {other} and {split}")

    for split in splits:
        documents, projects = set(), set()
        for document in split.documents:
            texts = split.texts[document.id]
            if document.text_layer:
                key = document_key(texts)
                add("document", key, split.name, document.id, key in documents)
                documents.add(key)
            key = project_key(document.project_facts())
            if key:
                add("project", key, split.name, document.id, key in projects)
                projects.add(key)
            add("layout", document.layout, split.name, document.layout)
            for line in line_patterns(texts):
                add("line", fingerprint(line), split.name, repr(line))
    return sorted(set(problems))


def check_manifest(split: Split) -> list[str]:
    """Do these files match the ones that the manifest describes?"""
    recorded = json.loads(MANIFEST.read_text(encoding="utf-8"))["splits"][split.name]
    actual = summary(split.name, split.documents, split.folder)
    problems = [
        f"{key} is {actual[key]}, the manifest says {recorded[key]}"
        for key in recorded
        if actual[key] != recorded[key]
    ]
    sums = (split.folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for line in sums:
        expected, name = line.split()
        if sha256(split.folder / "pdfs" / name) != expected:
            problems.append(f"{name} was changed after it was made")
    return problems


def main() -> int:
    splits = [load(name, OUTPUT / name) for name in COUNTS]
    failed = 0

    def report(title: str, problems: list[str]) -> None:
        nonlocal failed
        failed += bool(problems)
        print(f"{'FAIL' if problems else 'ok  '}  {title}")
        for problem in problems[:10]:
            print(f"        {problem}")
        if len(problems) > 10:
            print(f"        and {len(problems) - 10} more")

    for split in splits:
        count = COUNTS[split.name]
        report(
            f"{split.name}: exactly {count} records and PDFs, unique IDs", check_ids(split, count)
        )
        report(
            f"{split.name}: every answer is in its place in its PDF",
            check_pdfs_match_answers(split),
        )
        report(f"{split.name}: values, units and sizes", check_values(split))
        report(f"{split.name}: layouts and difficulties are all there", check_variety(split))
        report(f"{split.name}: no real personal details", check_no_personal_data(split))
        report(f"{split.name}: same files as the manifest", check_manifest(split))
    report("nothing is shared between splits, or with the final test", check_no_leaks(splits))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
