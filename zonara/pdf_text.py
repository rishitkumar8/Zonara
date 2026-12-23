"""Get the text of a PDF, with the place of each piece on the page.

A Segment is text that was drawn close together on one line. A table cell is one segment, and so
is a line of a letter.
"""

from dataclasses import dataclass
from threading import Lock

import pypdfium2 as pdfium

MAX_BYTES = 4 * 1024 * 1024
MAX_PAGES = 10
MAX_CHARACTERS = 50_000  # a plan with more text than this would be slow to read

_pdfium_lock = Lock()  # PDFium can only do one thing at a time


class UnreadablePdf(ValueError):
    """The message is shown to the user."""


@dataclass(frozen=True)
class Segment:
    text: str
    page: int  # starting at 1
    left: float
    bottom: float
    right: float
    top: float

    @property
    def height(self) -> float:
        return self.top - self.bottom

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
            segments, characters = [], 0
            for number in range(1, count + 1):
                page = pdf[number - 1].get_textpage()
                characters += page.count_chars()
                if characters > MAX_CHARACTERS:
                    raise UnreadablePdf("The PDF has too much text.")
                segments += _segments(page, number)
        finally:
            pdf.close()
    if not segments:
        raise UnreadablePdf("This PDF has no text inside. It may be a scan. Type the numbers instead.")
    return segments, count


def _segments(page: pdfium.PdfTextPage, number: int) -> list[Segment]:
    found, text, box = [], "", None

    def finish():
        nonlocal text, box
        if box and text.strip():
            found.append(Segment(" ".join(text.split()), number, *box))
        text, box = "", None

    for index in range(page.count_chars()):
        character = page.get_text_range(index, 1)
        if character in ("\r", "\n", ""):
            finish()
            continue
        # Loose boxes have the same height for every letter of a font.
        left, bottom, right, top = page.get_charbox(index, loose=True)
        if character.isspace():
            text += " "
            continue
        if box:
            size = box[3] - box[1]
            if abs(bottom - box[1]) > size * 0.5 or not -size < left - box[2] < size * 1.2:
                finish()
        text += character
        box = (
            (min(box[0], left), min(box[1], bottom), max(box[2], right), max(box[3], top))
            if box
            else (left, bottom, right, top)
        )
    finish()
    return found
