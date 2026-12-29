"""The trained plan reader: it learned from made-up plans which value belongs to which field.

It uses the same steps as the fixed patterns, except for one. zonara/candidates.py finds the values,
and here a small model looks at the words around a value and scores each field. The model is a
weighted sum of words, so every decision can be explained. It never sees the value itself, its place
on the page, or the name of the file.

This file only uses a saved model. training/train.py makes it. See docs/model-card.md.
"""

import math
import re
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Literal

from pydantic import Field, FiniteFloat, model_validator

from .candidates import BLANK, PATTERN, Candidate, Sentence, find_candidates, find_sentences

# The rules for joining several mentions, and for special cases, are the same for both readers.
from .pattern_reader import _predict, _special_cases
from .pdf_text import Segment
from .plan_schema import FIELDS, Kind, Strict
from .prediction import Prediction, ReaderOutput, Status, read_plan

MODEL_FILE = Path(__file__).parent / "plan_model.json"

NOT_AN_ANSWER = "not an answer"
CLASSES = (*FIELDS, NOT_AN_ANSWER)
NO_VALUE = "no value"  # words with no value beside them, such as a label with a scribble

# A length cannot be a date, so each kind of value has its own possible fields.
ALLOWED: dict[str, tuple[int, ...]] = {
    kind.value: tuple(
        index
        for index, name in enumerate(CLASSES)
        if name == NOT_AN_ANSWER or FIELDS[name].kind == kind
    )
    for kind in Kind
} | {NO_VALUE: tuple(range(len(CLASSES)))}

# Common words that say nothing about a field. Without this list the model learned that "was"
# points to a date, only because the training pages say "was submitted on".
FILLER = frozenset(
    "a an and are as at be been by for has have in is it its of on or our that the their this was"
    " we were will with".split()
)

# What the model sees


@dataclass(frozen=True)
class Clue:
    """The words around one value. Digits are replaced, so no number can be learned."""

    kind: str
    label: tuple[str, ...]  # above, below or beside a value that stands alone
    before: tuple[str, ...]
    after: tuple[str, ...]
    column: tuple[str, ...]  # the title of the table column
    sentence: tuple[str, ...]


def clue_for(candidate: Candidate) -> Clue:
    return Clue(
        kind=candidate.kind.value,
        label=words(candidate.label),
        before=words(candidate.before),
        after=words(candidate.after),
        column=words(candidate.column),
        sentence=words(candidate.sentence),
    )


def clue_without_value(text: str) -> Clue:
    before, _, after = text.partition(BLANK)
    return Clue(NO_VALUE, (), words(before), words(after), (), words(text))


def words(text: str) -> tuple[str, ...]:
    text = PATTERN.sub(" ", text).lower()
    found = re.findall(r"[a-z]+|[+&]", re.sub(r"[^\W\d_]*\d\S*", " ", text))
    return tuple(word for word in found if word not in FILLER)


class Settings(Strict):
    """How words become features. Training chooses these, and the saved model keeps them."""

    pairs: bool = True  # two words in a row, such as "side setback"
    letters: bool = True  # parts of words, which survive a typing mistake
    sentence: bool = True  # the rest of the sentence, and not only the nearest words
    column: bool = True


def features(clue: Clue, settings: Settings) -> list[str]:
    near = [clue.label, clue.before, clue.after]
    found = {f"word {word}" for part in near for word in part} | {f"kind {clue.kind}"}
    if clue.before:
        found.add(f"just before {clue.before[-1]}")
    if clue.after:
        found.add(f"just after {clue.after[0]}")
    if settings.pairs:
        found |= {f"pair {one} {two}" for part in near for one, two in pairwise(part)}
    if settings.letters:
        for word in {word for part in near for word in part if len(word) > 3}:
            padded = f"<{word}>"
            found |= {f"letters {padded[i : i + 4]}" for i in range(len(padded) - 3)}
    if settings.sentence:
        nearby = {word for part in near for word in part}
        found |= {f"sentence {word}" for word in clue.sentence if word not in nearby}
    if settings.column and clue.column:
        found.add(f"column {' '.join(clue.column)}")
    return sorted(found)


# The saved model


class Limits(Strict):
    """When a score is high enough. Chosen on the validation applications."""

    clear: float = Field(ge=0.5, le=1)  # one field with this score is an answer
    possible: float = Field(gt=0, le=0.5)  # a field with this score is a possible answer


class Model(Strict):
    format: Literal[1]
    name: str
    classes: list[str]
    settings: Settings
    limits: Limits
    start: list[FiniteFloat]  # the score of each class before any word
    weights: dict[str, list[FiniteFloat]]  # for each feature, a number for each class
    training: dict  # where it came from. Nothing here changes a prediction

    @model_validator(mode="after")
    def parts_fit(self):
        if tuple(self.classes) != CLASSES:
            raise ValueError("The model was trained for other fields. Train it again.")
        if any(len(row) != len(CLASSES) for row in [self.start, *self.weights.values()]):
            raise ValueError("Every feature needs one weight for each class.")
        return self

    def scores(self, clue: Clue) -> dict[str, float]:
        """A share for each possible class. Together they are 1. They are not probabilities of
        being right: see the model card."""
        rows = [self.weights[f] for f in features(clue, self.settings) if f in self.weights]
        allowed = ALLOWED[clue.kind]
        sums = [self.start[i] + sum(row[i] for row in rows) for i in allowed]
        highest = max(sums)
        powers = [math.exp(total - highest) for total in sums]
        return {CLASSES[i]: p / sum(powers) for i, p in zip(allowed, powers, strict=True)}


@cache
def load_model(path: Path = MODEL_FILE) -> Model:
    return Model.model_validate_json(path.read_text(encoding="utf-8"))


# Reading a plan


def read_with_model(segments: list[Segment], model: Model) -> ReaderOutput:
    sentences = find_sentences(segments)
    candidates = find_candidates(segments, centered_labels=False)
    clear: dict[str, list[Candidate]] = defaultdict(list)
    vague: list[tuple[Candidate, list[str]]] = []
    clear_scores: dict[str, list[float]] = defaultdict(list)
    vague_scores: dict[str, list[float]] = defaultdict(list)
    for candidate in candidates:
        share = model.scores(clue_for(candidate))
        fields = decide(share, model.limits)
        if len(fields) == 1 and share[fields[0]] >= model.limits.clear:
            clear[fields[0]].append(candidate)
            clear_scores[fields[0]].append(share[fields[0]])
        elif fields:
            vague.append((candidate, fields))
            for name in fields:
                vague_scores[name].append(share[name])
    # A vague label can only be a field that is not given clearly somewhere else.
    unclear: dict[str, list[tuple[Candidate, list[str]]]] = defaultdict(list)
    for candidate, fields in vague:
        could_be = [name for name in fields if name not in clear]
        for name in could_be:
            unclear[name].append((candidate, could_be))
    answers = [candidate for found in clear.values() for candidate in found]
    answers += [candidate for candidate, _ in vague]
    unreadable: dict[str, str] = {}
    unreadable_scores: dict[str, list[float]] = {}
    for text in without_a_value(sentences, candidates, answers):
        share = model.scores(clue_without_value(text))
        best = max(share, key=share.__getitem__)
        if best != NOT_AN_ANSWER and share[best] >= model.limits.clear:
            unreadable.setdefault(best, text)
            unreadable_scores.setdefault(best, [share[best]])
    predictions = {}
    for name in FIELDS:
        found = _predict(clear[name], unclear[name], unreadable.get(name))
        # The weakest mention that was used decides, so that a good one does not hide it.
        used = clear_scores[name] or vague_scores[name] or unreadable_scores.get(name)
        score = round(min(used), 3) if used and found.status != Status.NOT_FOUND else None
        predictions[name] = found.model_copy(update={"score": score})
    return ReaderOutput(fields=predictions, special_cases=_special_cases(sentences))


def decide(share: dict[str, float], limits: Limits) -> list[str]:
    """The field of a value, or the possible fields. An empty list means it is not an answer."""
    possible = {name: score for name, score in share.items() if name != NOT_AN_ANSWER}
    best = max(possible, key=possible.__getitem__)
    if possible[best] >= limits.clear:
        return [best]
    if sum(possible.values()) <= share[NOT_AN_ANSWER]:
        return []
    return [name for name, score in possible.items() if score >= limits.possible]


def without_a_value(
    sentences: list[Sentence], candidates: list[Candidate], answers: list[Candidate]
) -> list[str]:
    """The labels and sentences that have no answer beside them. In a table, a label can have a
    limit beside it and still miss its answer."""
    used = {c.sentence for c in candidates} | {c.label for c in answers}
    return [s.text.strip() for s in sentences if s.text not in used and words(s.text)]


def read_pdf(data: bytes, model: Model | None = None) -> Prediction:
    model = model or load_model()
    return read_plan(data, lambda segments: read_with_model(segments, model), model.name)
