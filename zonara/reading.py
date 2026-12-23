"""Read the facts of a project from a PDF.

The AI model is a "reader": a function that takes page images and returns a Reading.
Everything around it lives here, so the reader can be replaced or tested without AI.
Nothing read from a PDF is checked against the rules until the user confirms it.
"""

import io
from collections import defaultdict
from collections.abc import Callable
from threading import Lock
from typing import Literal

import pypdfium2 as pdfium
from pydantic import BaseModel, Field

from .models import Project

MAX_BYTES = 4 * 1024 * 1024
MAX_PAGES = 10
LONGEST_SIDE = 2000  # pixels, so that a large plan sheet does not use too much memory
MAX_SCALE = 150 / 72  # 150 dots per inch

FACTS = tuple(name for name in Project.model_fields if name != "special_cases")

_pdfium_lock = Lock()  # PDFium can only do one thing at a time


class UnreadablePdf(ValueError):
    """The message is shown to the user."""


class FactFound(BaseModel):
    fact: Literal[FACTS]
    value: str
    page: int = Field(description="The page that shows this value, starting at 1.")


class Reading(BaseModel):
    """What the reader returns. It leaves out anything that the PDF does not show."""

    facts: list[FactFound] = []
    # [] means the PDF says that none apply. None means it does not say.
    special_cases: list[str] | None = None


Reader = Callable[[list[bytes]], Reading]


class CleanReading(BaseModel):
    """A reading that is ready for the user to confirm."""

    facts: dict[str, FactFound]
    conflicting: list[str]  # the PDF gives more than one value, so the user must choose
    special_cases: list[str] | None


def pdf_to_images(data: bytes) -> list[bytes]:
    """Turn each page into a PNG."""
    if len(data) > MAX_BYTES:
        raise UnreadablePdf(f"The PDF is larger than {MAX_BYTES // 1024**2} MB.")
    with _pdfium_lock:
        try:
            pdf = pdfium.PdfDocument(data)
        except pdfium.PdfiumError as error:
            raise UnreadablePdf(
                "This file could not be opened. Use a PDF without a password."
            ) from error
        try:
            if not 1 <= len(pdf) <= MAX_PAGES:
                raise UnreadablePdf(f"The PDF must have 1 to {MAX_PAGES} pages.")
            return [_page_to_png(page) for page in pdf]
        finally:
            pdf.close()


def _page_to_png(page: pdfium.PdfPage) -> bytes:
    scale = min(MAX_SCALE, LONGEST_SIDE / max(page.get_size()))
    png = io.BytesIO()
    page.render(scale=scale).to_pil().save(png, "PNG")
    return png.getvalue()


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
