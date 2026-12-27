"""Read the real plans in private/real-plans/ on this computer, and compare them with your records.

    python scripts/check_real_plans.py

docs/real-plans.md explains how to fill in a record. Nothing is sent anywhere, and nothing is used
for training. The report stays in the same private folder, without words or values from a plan.
"""

import argparse
import asyncio
import math
import re
import sys
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from zonara.isolated import read_isolated  # noqa: E402
from zonara.plan_schema import FIELDS  # noqa: E402
from zonara.prediction import FieldPrediction, Status  # noqa: E402
from zonara.reading import MAX_BYTES  # noqa: E402

FOLDER = ROOT / "private" / "real-plans"

RIGHT = "right"
WRONG = "wrong"
UNCLEAR = "called unclear"
MISSED = "missed"
FALSE = "false value"  # the record says that the plan does not give this
ABSENT = "correctly empty"
NOT_CHECKED = "found, but not checked by you"
NOTHING = "not found, and not checked by you"


def result(record: dict, found: FieldPrediction, checked: bool) -> str:
    """Only a value that a person was sure of can make an answer right or wrong."""
    gave_one = found.status == Status.FOUND and found.reading.value is not None
    if not checked or not _yes(record["sure"]):
        return NOTHING if found.status == Status.NOT_FOUND else NOT_CHECKED
    if record["value"] is None:
        return ABSENT if found.status == Status.NOT_FOUND else FALSE
    if found.status == Status.NOT_FOUND:
        return MISSED
    if not gave_one:
        return UNCLEAR
    return RIGHT if _same(record["value"], found.reading.value) else WRONG


def page_agrees(record: dict, found: FieldPrediction) -> bool:
    pages = {mention.page for mention in found.reading.mentions} if found.reading else set()
    return record["page"] in pages


def _yes(answer) -> bool:
    return answer is True or str(answer).strip().lower() == "yes"  # YAML reads yes as true


def _same(one, other) -> bool:
    if isinstance(one, str) and re.fullmatch(r"(?i)yes|no", one.strip()):
        one = one.strip().lower() == "yes"
    if isinstance(one, bool) or isinstance(other, bool | date):
        return one == other
    try:
        return math.isclose(float(str(one).replace(",", "")), float(other), abs_tol=0.01)
    except ValueError:
        return False


async def check(path: Path) -> list[str]:
    record = yaml.safe_load(path.read_text(encoding="utf-8"))
    plan = record["plan"]
    lines = [
        f"## {plan['document_id'] or path.stem}",
        "",
        f"- Source: {plan['source_url'] or 'not written down'}",
        f"- Opened on: {plan['retrieved_on'] or 'not written down'}",
    ]
    saved = record["file"]["saved_as"]
    if not saved:
        return [*lines, "- Not read: the record names no file.", ""]
    file = (ROOT / saved).resolve()
    if not file.is_relative_to(FOLDER.resolve()) or not file.is_file():
        return [*lines, "- Not read: the file is not in private/real-plans/.", ""]
    with file.open("rb") as opened:
        reply = await read_isolated(opened.read(MAX_BYTES + 1))
    if reply.problem:
        return [*lines, f"- Text could be read: **no** ({reply.problem.value})", ""]

    checked = bool(record["checked"]["by_me_on"])
    fields = reply.reading.prediction.fields
    results = {name: result(record["fields"][name], fields[name], checked) for name in FIELDS}
    judged = [r for r in results.values() if r not in (NOT_CHECKED, NOTHING)]
    something = sum(field.status != Status.NOT_FOUND for field in fields.values())
    places = [name for name, r in results.items() if r == RIGHT]
    agreeing = sum(page_agrees(record["fields"][name], fields[name]) for name in places)
    lines += [
        f"- Text could be read: **yes**, {reply.reading.prediction.pages} pages",
        f"- Fields with something found: {something} of {len(fields)}",
        f"- Fields that you checked: {len(judged)}",
        f"- Right among those: {sum(r in (RIGHT, ABSENT) for r in judged)}",
        f"- Right value on the page that you wrote down: {agreeing} of {len(places)}",
        "",
        "| Field | Result |",
        "| --- | --- |",
        *(f"| {FIELDS[name].meaning} | {found} |" for name, found in results.items()),
        "",
    ]
    if not checked:
        lines.insert(6, "- **Nothing is called right or wrong:** `checked: by_me_on` is empty.")
    return lines


async def report(folder: Path) -> str:
    records = sorted(folder.glob("*.yaml"))
    if not records:
        sys.exit("No records found. docs/real-plans.md explains how to make one for each plan.")
    lines = ["# Real plans, checked in private", "", f"Checked on {date.today()}.", ""]
    for path in records:
        try:
            lines += await check(path)
        except (yaml.YAMLError, KeyError, TypeError) as error:
            sys.exit(
                f"{path.name} does not look like docs/real-plan-record.yaml ({type(error).__name__})."
            )
    return "\n".join(lines)


def main() -> None:
    argparse.ArgumentParser(description=__doc__.splitlines()[0]).parse_args()
    text = asyncio.run(report(FOLDER))
    (FOLDER / "report.md").write_text(text, encoding="utf-8")
    print(text)
    print("Saved as private/real-plans/report.md. Read it before you share any of it.")


if __name__ == "__main__":
    main()
