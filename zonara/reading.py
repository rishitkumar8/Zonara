"""Read the facts of a project from a PDF.

A "reader" is a function that takes the text of a PDF, with the place of each piece, and returns
a Reading. Everything around it lives here, so readers can be replaced and compared.
Nothing read from a PDF is checked against the rules until the user confirms it.
"""

from collections import defaultdict
from collections.abc import Callable
from typing import Literal

from pydantic import BaseModel, Field

from .models import Project
from .pdf_text import Segment

FACTS = tuple(name for name in Project.model_fields if name != "special_cases")


class FactFound(BaseModel):
    fact: Literal[FACTS]
    value: str
    page: int = Field(description="The page that shows this value, starting at 1.")


class Reading(BaseModel):
    """What the reader returns. It leaves out anything that the PDF does not show."""

    facts: list[FactFound] = []
    # [] means the PDF says that none apply. None means it does not say.
    special_cases: list[str] | None = None


Reader = Callable[[list[Segment]], Reading]


class CleanReading(BaseModel):
    """A reading that is ready for the user to confirm."""

    facts: dict[str, FactFound]
    conflicting: list[str]  # the PDF gives more than one value, so the user must choose
    special_cases: list[str] | None


def clean(reading: Reading, page_count: int, known_cases: list[str]) -> CleanReading:
    """Drop anything that cannot be trusted enough to show the user."""
    found = defaultdict(list)
    for item in reading.facts:
        value = item.value.replace(",", "").strip()
        if value and 1 <= item.page <= page_count:
            found[item.fact].append(item.model_copy(update={"value": value}))

    facts, conflicting = {}, []
    for fact, items in found.items():
        if len({_comparable(item.value) for item in items}) == 1:
            facts[fact] = items[0]
        else:
            conflicting.append(fact)

    cases = reading.special_cases
    if cases:
        # If only unknown names are left, the answer is unknown. It is not "none apply".
        cases = [case for case in cases if case in known_cases] or None
    return CleanReading(facts=facts, conflicting=conflicting, special_cases=cases)


def _comparable(value: str) -> float | str:
    """Treat 24 and 24.0 as the same value."""
    try:
        return float(value)
    except ValueError:
        return value.lower()
