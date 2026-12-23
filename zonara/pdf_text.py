"""Get the text of a PDF, with the place of every letter.

A Segment is text that was drawn close together on one line. A table cell is one segment, and so
is a line of a letter.
"""

from dataclasses import dataclass

import pypdfium2 as pdfium

from .plan_schema import Box
from .reading import MAX_BYTES, MAX_PAGES, UnreadablePdf, _pdfium_lock

MAX_CHARACTERS = 50_000  # a plan with more text than this would be slow to read


@dataclass(frozen=True)
class Segment:
    text: str
    page: int  # starting at 1
    edges: tuple[tuple[float, float], ...]  # the left and right of each letter
    bottom: float
    top: float

    @property
    def left(self) -> float:
        return self.edges[0][0]

    @property
    def right(self) -> float:
        return self.edges[-1][1]

    @property
    def height(self) -> float:
        return self.top - self.bottom

    def box(self, start: int = 0, end: int | None = None) -> Box:
        """The place of some of the letters, in PDF points from the bottom left."""
        edges = self.edges[start:end]
        numbers = (edges[0][0], self.bottom, edges[-1][1], self.top)
        left, bottom, right, top = (round(number, 1) for number in numbers)
        return left, bottom, right, top

    def same_row(self, other: "Segment") -> bool:
        overlap = min(self.top, other.top) - max(self.bottom, other.bottom)
        return self.page == other.page and overlap > 0.5 * min(self.height, other.height)


def read_text(data: bytes) -> tuple[list[Segment], int]:
    """Return the segments of every page, and the number of pages."""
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
            count = len(pdf)
            if not 1 <= count <= MAX_PAGES:
                raise UnreadablePdf(f"The PDF must have 1 to {MAX_PAGES} pages.")
            segments: list[Segment] = []
            characters = 0
            for number in range(1, count + 1):
                page = pdf[number - 1].get_textpage()
                characters += page.count_chars()
                if characters > MAX_CHARACTERS:
                    raise UnreadablePdf("The PDF has too much text.")
                segments += _segments(page, number)
        finally:
            pdf.close()
    if not segments:
        raise UnreadablePdf("This PDF has no text inside. It may be a scan.")
    return segments, count


def _segments(page: pdfium.PdfTextPage, number: int) -> list[Segment]:
    found: list[Segment] = []
    letters: list[tuple[str, float, float]] = []  # letter, left, right
    bottom = top = 0.0

    def finish():
        while letters and letters[-1][0] == " ":
            letters.pop()
        if letters:
            text = "".join(letter for letter, _, _ in letters)
            edges = tuple((left, right) for _, left, right in letters)
            found.append(Segment(text, number, edges, bottom, top))
        letters.clear()

    for index in range(page.count_chars()):
        character = page.get_text_range(index, 1)
        if character in ("\r", "\n", ""):
            finish()
            continue
        if character.isspace():
            if letters and letters[-1][0] != " ":
                letters.append((" ", letters[-1][2], letters[-1][2]))
            continue
        # Loose boxes have the same height for every letter of a font.
        left, low, right, high = page.get_charbox(index, loose=True)
        if letters:
            size, end = top - bottom, letters[-1][2]
            if abs(low - bottom) > size * 0.5 or not -size < left - end < size * 1.2:
                finish()
        if letters:
            bottom, top = min(bottom, low), max(top, high)
        else:
            bottom, top = low, high
        letters += [(letter, left, right) for letter in character]
    finish()
    return found
