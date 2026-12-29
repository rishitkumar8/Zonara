"""Get the text of a PDF, with the place of every letter.

A Segment is text that was drawn close together on one line. A table cell is one segment, and so
is a line of a letter.

Architects often save a sheet sideways, with a note to turn it on the screen, and write some
dimensions up the side of a drawing. So every segment is measured along its own reading direction:
"left" is where its first letter is and "bottom" is under its letters, however the text is turned.
Only box() gives places on the sheet. docs/real-plan-reading.md
"""

import math
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass

import pypdfium2 as pdfium
import pypdfium2.raw as raw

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
    turn: int = 0  # quarter turns of the text on the unturned sheet: 1 reads down, 3 reads up

    @property
    def side(self) -> tuple[int, int]:
        """Only segments with the same side can be compared by place."""
        return self.page, self.turn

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
        numbers = _turned((edges[0][0], self.bottom, edges[-1][1], self.top), -self.turn)
        left, bottom, right, top = (round(number, 1) for number in numbers)
        return left, bottom, right, top

    def same_row(self, other: "Segment") -> bool:
        overlap = min(self.top, other.top) - max(self.bottom, other.bottom)
        return self.side == other.side and overlap > 0.5 * min(self.height, other.height)


class Rows:
    """Finds the segments at about the same height, without looking at all the others.

    A drawing has thousands of segments, and comparing each one with all the others took most of the
    time. Here each side of each page is cut into bands, and a segment is listed in every band that
    it touches.
    """

    BAND = 24.0  # points, so that ordinary text touches one or two bands
    MOST = 200  # a segment that touches more bands than this is kept apart

    def __init__(self, segments: list[Segment]):
        self.segments = segments
        self._bands: dict[tuple[tuple[int, int], int], list[int]] = defaultdict(list)
        self._tall: dict[tuple[int, int], list[int]] = defaultdict(list)
        for index, segment in enumerate(segments):
            bands = self._touched(segment.bottom, segment.top)
            if len(bands) > self.MOST:
                self._tall[segment.side].append(index)
            else:
                for band in bands:
                    self._bands[segment.side, band].append(index)

    def _touched(self, bottom: float, top: float) -> range:
        return range(math.floor(bottom / self.BAND), math.floor(top / self.BAND) + 1)

    def near(self, segment: Segment, reach: float = 0) -> Iterator[tuple[int, Segment]]:
        """Every segment that is at most this far above or below, in the order of the PDF."""
        bottom, top = segment.bottom - reach, segment.top + reach
        bands = self._touched(bottom, top)
        if len(bands) > self.MOST:
            found = {
                index for index, other in enumerate(self.segments) if other.side == segment.side
            }
        else:
            found = set(self._tall[segment.side]) if segment.side in self._tall else set()
            for band in bands:
                found.update(self._bands.get((segment.side, band), ()))
        for index in sorted(found):
            other = self.segments[index]
            if other.bottom <= top and other.top >= bottom:
                yield index, other


def _turned(box: tuple[float, ...], turn: int) -> tuple[float, float, float, float]:
    """The same box, seen after this many quarter turns of the sheet."""
    left, bottom, right, top = box
    for _ in range(turn % 4):
        left, bottom, right, top = -top, left, -bottom, right
    return left, bottom, right, top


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
    words: dict[int, list[str]] = defaultdict(list)
    for segment in segments:
        words[segment.page].append(segment.text)
    # One page that can be read is enough. zonara/upload.py names the others.
    if words and all(is_mostly_codes("".join(page)) for page in words.values()):
        raise UnreadablePdf("The letters of this PDF cannot be read.")
    return segments, count


def is_mostly_codes(text: str) -> bool:
    """Some fonts come without a list of their letters, and give codes instead of words."""
    visible = [letter for letter in text if not letter.isspace()]
    return 2 * sum(letter.isprintable() for letter in visible) < len(visible)


@dataclass
class _Letter:
    text: str
    left: float
    right: float
    bottom: float
    top: float

    @property
    def height(self) -> float:
        return self.top - self.bottom


def _segments(page: pdfium.PdfTextPage, number: int) -> list[Segment]:
    found: list[Segment] = []
    letters: list[_Letter] = []
    bottom = top = 0.0
    turn = 0
    guessed_break = False

    def finish():
        while letters and letters[-1].text == " ":
            letters.pop()
        if letters:
            _write_out_fractions(letters)
            text = "".join(letter.text for letter in letters)
            edges = tuple((letter.left, letter.right) for letter in letters)
            found.append(Segment(text, number, edges, bottom, top, turn))
        letters.clear()

    for index in range(page.count_chars()):
        character = page.get_text_range(index, 1)
        if character in ("\r", "\n", ""):
            if raw.FPDFText_IsGenerated(page, index) == 1:
                guessed_break = True  # the PDF has no line break here. The next letter decides
            else:
                finish()
            continue
        if character.isspace():
            if letters and letters[-1].text != " ":
                end = letters[-1]
                letters.append(_Letter(" ", end.right, end.right, end.bottom, end.top))
            continue
        # Loose boxes have the same height for every letter of a font.
        now = _turn(page, index)
        left, low, right, high = _turned(page.get_charbox(index, loose=True), now)
        if letters:
            size, end = top - bottom, letters[-1].right
            most = 0.25 if guessed_break else 1.2  # of the height of the text
            small = character.isdecimal() and high - low < 0.8 * size  # part of a fraction
            if (
                now != turn
                or abs(low - bottom) > size * (0.75 if small else 0.5)
                or not -size < left - end < size * most
            ):
                finish()
        guessed_break = False
        if letters:
            bottom, top = min(bottom, low), max(top, high)
        else:
            bottom, top, turn = low, high, now
        letters += [_Letter(letter, left, right, low, high) for letter in character]
    finish()
    return found


def _turn(page: pdfium.PdfTextPage, index: int) -> int:
    """How many quarter turns make this letter upright. Slanted text goes to the nearest one."""
    angle = raw.FPDFText_GetCharAngle(page, index)
    return round(angle / (math.pi / 2)) % 4 if angle > 0 else 0


def _write_out_fractions(letters: list[_Letter]) -> None:
    """Write 7 with a small 1 above a small 2 as "7 1/2". Without this it would become "712"."""
    size = max(letter.height for letter in letters)
    at = 0
    while at < len(letters):
        numerator = _small_digits(letters, at, size)
        if not numerator:
            at += 1
            continue
        middle = at + numerator
        next_ = middle + 1 if middle < len(letters) and letters[middle].text == " " else middle
        denominator = _small_digits(letters, next_, size)
        above, below = letters[at], letters[next_] if denominator else None
        if below and above.bottom - below.bottom > 0.25 * below.height:
            slash = _Letter("/", letters[middle - 1].right, below.left, below.bottom, above.top)
            letters[middle:next_] = [slash]
            if at and letters[at - 1].text.isdecimal():
                letters.insert(at, _Letter(" ", above.left, above.left, above.bottom, above.top))
                middle += 1
            at = middle + 1 + denominator
        else:
            at = middle


def _small_digits(letters: list[_Letter], start: int, size: float) -> int:
    """How many digits from here on are small and stand at the same height."""
    end = start
    while (
        end < len(letters)
        and letters[end].text.isdecimal()
        and letters[end].height < 0.8 * size
        and abs(letters[end].bottom - letters[start].bottom) < 0.1 * size
    ):
        end += 1
    return end - start
