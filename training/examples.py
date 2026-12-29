"""Turn the made-up applications into examples for the model: words around a value, and its field.

Only the training part may teach the model, and only the validation part may help to choose its
settings. Nothing here can open the practice part or the final test.
"""

from collections import Counter
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, get_args

from evaluation.score import DATA, load
from zonara.candidates import BLANK, Candidate, find_candidates, find_sentences, label_for
from zonara.pdf_text import Segment, UnreadablePdf, read_text
from zonara.plan_schema import Box, Document, Mention
from zonara.trained_reader import (
    NOT_AN_ANSWER,
    Clue,
    clue_for,
    clue_without_value,
    without_a_value,
)

Part = Literal["train", "validation"]
SCAN = "a scan without text"


class BrokenLabel(ValueError):
    """A known answer that does not fit its PDF. Training stops, or it would teach a mistake."""


@dataclass(frozen=True)
class Example:
    clue: Clue
    fields: tuple[str, ...]  # more than one if the label is vague
    document: str


@dataclass(frozen=True)
class Plan:
    """One application that is ready to use: its text, its known answers, and its examples."""

    document: Document
    segments: list[Segment]
    examples: list[Example]


def load_plans(part: Part, folder: Path = DATA) -> tuple[list[Plan], Counter]:
    """Return the usable applications, and why others were left out."""
    if part not in get_args(Part):
        raise PermissionError(f"Training must not use {part!r}.")
    documents = load(folder / part)  # also checks that no file has changed
    if any(document.split != part for document in documents):
        raise BrokenLabel(f"A record in {part} belongs to another part.")
    plans: list[Plan] = []
    left_out: Counter[str] = Counter()
    with ProcessPoolExecutor() as pool:
        paths = [folder / part / "pdfs" / f"{document.id}.pdf" for document in documents]
        for plan in pool.map(_prepare, documents, paths, chunksize=25):
            if isinstance(plan, str):
                left_out[plan] += 1
            else:
                plans.append(plan)
    return plans, left_out


def _prepare(document: Document, path: Path) -> Plan | str:
    try:
        segments, _ = read_text(path.read_bytes())
    except UnreadablePdf as error:
        if document.text_layer:
            raise BrokenLabel(f"{document.id}: {error}") from error
        return SCAN
    return Plan(document, segments, list(make_examples(document, segments)))


def make_examples(document: Document, segments: list[Segment]) -> Iterator[Example]:
    sentences = find_sentences(segments)
    candidates = find_candidates(segments, centered_labels=False)
    fields: dict[int, tuple[str, ...]] = {}
    unreadable: dict[str, str] = {}
    for name, reading in document.fields.items():
        for mention in reading.mentions:
            if mention.text is None:
                unreadable[_words_beside(mention, segments)] = name
                continue
            matches = [i for i, c in enumerate(candidates) if _same_place(c, mention)]
            if len(matches) != 1:
                raise BrokenLabel(
                    f"{document.id}: {mention.text!r} for {name} matches {len(matches)} values"
                )
            fields[matches[0]] = tuple(mention.could_be) or (name,)
    for index, candidate in enumerate(candidates):
        yield Example(clue_for(candidate), fields.get(index, (NOT_AN_ANSWER,)), document.id)
    answers = [candidates[index] for index in fields]
    phrases = without_a_value(sentences, candidates, answers)
    names = [next((f for end, f in unreadable.items() if _misses(t, end)), None) for t in phrases]
    if set(names) - {None} != set(unreadable.values()):
        return  # it is not clear which words belong to the scribble, so do not teach any of them
    for text, name in zip(phrases, names, strict=True):
        yield Example(clue_without_value(text), (name or NOT_AN_ANSWER,), document.id)


def _misses(text: str, ending: str) -> bool:
    return bool(ending) and (f"{ending} {BLANK}" in text or text.endswith(ending))


def _same_place(candidate: Candidate, mention: Mention) -> bool:
    return (
        candidate.page == mention.page
        and any(_overlap(candidate.box, box) for box in mention.boxes)
        and candidate.converted.value == mention.value
        and candidate.converted.low == mention.low
    )


def _overlap(one: Box, other: Box) -> bool:
    return all(min(one[i + 2], other[i + 2]) > max(one[i], other[i]) for i in (0, 1))


def _words_beside(mention: Mention, segments: list[Segment]) -> str:
    """The last words before a scribbled-out value, or the label above or below it."""
    left, bottom, right, top = mention.boxes[0]
    scribble = Segment(BLANK, mention.page, ((left, right),), bottom, top)
    row = [s for s in segments if s.same_row(scribble) and s.right <= left + 1]
    beside = max(row, key=lambda s: s.right, default=None)
    if beside and left - beside.right < 1.5 * beside.height:
        return " ".join(beside.text.split()[-3:])
    return label_for(scribble, segments)
