"""Make the made-up applications, with the place of every answer.

    python -m dataset.make

The files go to data/plans/, which is not stored in the repository because the same command always
makes the same files. dataset/manifest.json records what they should be.
"""

import argparse
import hashlib
import json
import random
import shutil
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from zonara.plan_schema import (
    FIELDS,
    SCHEMA_VERSION,
    Document,
    Reading,
    SpecialCases,
    State,
)

from .drawing import Sheet, scan
from .facts import CONDITIONS, Project, invent
from .layouts import FAMILIES, FONTS, Layout, page_size
from .wording import WORDING

ROOT = Path(__file__).parent.parent
OUTPUT = ROOT / "data" / "plans"
MANIFEST = Path(__file__).parent / "manifest.json"

SEED = 2027
COUNTS = {"train": 2000, "validation": 200, "practice": 20}
PREFIX = {"train": "TR", "validation": "VA", "practice": "PR"}


def make_one(split: str, number: int, folder: Path, seed: int = SEED) -> Document:
    """Each document has its own random numbers, so documents can be made in any order."""
    rng = random.Random(f"{seed}-{split}-{number}")
    families = FAMILIES[split]
    layout = families[number % len(families)]
    doc_id = f"{PREFIX[split]}-{number:04d}"
    path = folder / f"{doc_id}.pdf"

    wording = WORDING[split]
    # Practice is small, so its documents take turns to have each condition.
    chosen = [name for name, share in CONDITIONS.items() if share]
    always = chosen[number % len(chosen)] if split == "practice" else None
    project = invent(rng, wording, always)
    sheet = Sheet(path, page_size(layout, rng), rng.choice(FONTS), doc_id, rng)
    Layout(sheet, project, wording, rng).draw(layout)

    items = [item for item in [*project.items, *project.repeats] if item.field]
    scanned = "scanned page" in project.conditions
    if scanned:
        scan(path, doc_id, [*(item.mention for item in items), *project.cases], rng)
    return Document(
        id=doc_id,
        split=split,  # type: ignore[arg-type]  # Pydantic checks it
        layout=layout,
        pages=sheet.page,
        text_layer=not scanned,
        conditions=[name for name in CONDITIONS if name in project.conditions],
        fields=_readings(items),
        special_cases=_special_cases(project),
    )


def _readings(items) -> dict[str, Reading]:
    readings = {}
    for name in FIELDS:
        clear = [item.mention for item in items if item.field == name and not item.mention.could_be]
        unclear = [item.mention for item in items if name in item.mention.could_be]
        first = clear[0] if clear else None
        if unclear:
            readings[name] = Reading(state=State.AMBIGUOUS, mentions=unclear)
        elif first is None:
            readings[name] = Reading(state=State.ABSENT)
        elif first.text is None:
            readings[name] = Reading(state=State.ILLEGIBLE, mentions=clear)
        elif first.low is not None:
            readings[name] = Reading(
                state=State.RANGE, low=first.low, high=first.high, mentions=clear
            )
        elif len({mention.value for mention in clear}) > 1:
            readings[name] = Reading(state=State.CONFLICTING, mentions=clear)
        else:
            state = State.APPROXIMATE if first.approximate else State.STATED
            readings[name] = Reading(state=state, value=first.value, mentions=clear)
    return readings


def _special_cases(project: Project) -> SpecialCases:
    if not project.cases:
        return SpecialCases(state="absent")
    names = sorted(case.case for case in project.cases if case.case)
    return SpecialCases(state="stated", value=names, mentions=project.cases)


def _line(job) -> str:
    return make_one(*job).model_dump_json()


def make(split: str, count: int, folder: Path, seed: int = SEED) -> list[Document]:
    """Write folder/pdfs/*.pdf, folder/answers.jsonl and folder/SHA256SUMS."""
    pdfs = folder / "pdfs"
    if pdfs.exists():
        shutil.rmtree(pdfs)
    pdfs.mkdir(parents=True)
    with ProcessPoolExecutor() as pool:
        jobs = [(split, number, pdfs, seed) for number in range(1, count + 1)]
        lines = list(pool.map(_line, jobs, chunksize=25))
    (folder / "answers.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    sums = [f"{sha256(path)}  {path.name}" for path in sorted(pdfs.glob("*.pdf"))]
    (folder / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
    return [Document.model_validate_json(line) for line in lines]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _text_pdfs_sha256(documents: list[Document], folder: Path) -> str:
    """Scans are left out, because their pixels can differ between versions of the image library."""
    sums = [sha256(folder / "pdfs" / f"{d.id}.pdf") for d in documents if d.text_layer]
    return hashlib.sha256("".join(sums).encode()).hexdigest()


def summary(split: str, documents: list[Document], folder: Path) -> dict:
    states = Counter(reading.state.value for d in documents for reading in d.fields.values())
    return {
        "count": len(documents),
        "seed": SEED,
        "layouts": dict(sorted(Counter(d.layout for d in documents).items())),
        "conditions": {name: sum(name in d.conditions for d in documents) for name in CONDITIONS},
        "field_states": {state.value: states[state.value] for state in State},
        "pages": {str(n): c for n, c in sorted(Counter(d.pages for d in documents).items())},
        "answers_sha256": sha256(folder / "answers.jsonl"),
        "pdfs_sha256": _text_pdfs_sha256(documents, folder),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--update-manifest", action="store_true", help="after changing the generator on purpose"
    )
    options = parser.parse_args()
    splits = {}
    for split, count in COUNTS.items():
        folder = OUTPUT / split
        splits[split] = summary(split, make(split, count, folder), folder)
        print(f"{split}: {count} applications in {folder.relative_to(ROOT)}")
    if options.update_manifest:
        manifest = {"schema_version": SCHEMA_VERSION, "splits": splits}
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
