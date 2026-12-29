"""Read an uploaded plan: check the file, find the values, and cut out a picture of each place.

The PDF stays in memory and is never written to a disk. Nothing here decides whether a plan meets a
rule, and a person confirms every value before any rule is checked.
"""

import base64
import io
import time
import unicodedata
from ctypes import byref, c_int
from enum import StrEnum
from typing import Annotated

import pypdfium2 as pdfium
import pypdfium2.raw as raw
from PIL import ImageDraw, ImageOps
from pydantic import BaseModel, Field

from .pattern_reader import NAME, read_with_patterns
from .pdf_text import MAX_CHARACTERS, is_mostly_codes, read_text
from .plan_schema import Box
from .prediction import Prediction
from .reading import MAX_BYTES, MAX_PAGES, UnreadablePdf, _pdfium_lock

# On the 190 validation PDFs with text, the fixed patterns gave no false value and the trained model
# gave 26. See docs/comparison.md. Change the reader here, and write down why.
READER_NAME, read_segments = NAME, read_with_patterns

MAX_PICTURES = 60  # a plan can repeat a value many times, and the reply has to stay small
PICTURE_SECONDS = 4  # later places are shown as words only
PICTURE_WIDTH = 900  # pixels

# When a page counts as a scan. These numbers separate the made-up plans, where a page with text has
# at least 94 letters and no picture. On real plans only the counts are known. docs/pdf-safety.md
LITTLE_TEXT = 100  # visible letters
LARGE_PICTURE = 0.5  # of the page
MANY_LINES = 500  # a drawing that can have its letters saved as lines
MANY_CODES = 20  # letters that cannot be read. The dimensions of a drawing can be among them


class Problem(StrEnum):
    EMPTY = "empty"
    TOO_LARGE = "too_large"
    NOT_A_PDF = "not_a_pdf"
    DAMAGED = "damaged"
    PASSWORD = "password"
    TOO_MANY_PAGES = "too_many_pages"
    TOO_MUCH_TEXT = "too_much_text"
    NO_TEXT = "no_text"
    TOO_SLOW = "too_slow"
    TOO_MUCH_MEMORY = "too_much_memory"
    CRASHED = "crashed"
    BUSY = "busy"
    FAILED = "failed"


# The HTTP status, and what the user sees.
EXPLAINED: dict[Problem, tuple[int, str]] = {
    Problem.EMPTY: (422, "This file is empty. Choose another PDF."),
    Problem.TOO_LARGE: (
        413,
        f"This file is larger than {MAX_BYTES // 1024**2} MB. Choose a smaller PDF.",
    ),
    Problem.NOT_A_PDF: (415, "This file is not a PDF. Save your plan as a PDF and try again."),
    Problem.DAMAGED: (422, "This PDF is damaged and could not be opened. Export it again."),
    Problem.PASSWORD: (422, "This PDF needs a password. Save a copy without one and try again."),
    Problem.TOO_MANY_PAGES: (
        422,
        f"This PDF has too many pages. Zonara reads up to {MAX_PAGES}.",
    ),
    Problem.TOO_MUCH_TEXT: (
        422,
        "This PDF has too much text to read. Upload only the pages with the numbers.",
    ),
    Problem.NO_TEXT: (
        422,
        "This PDF has no text that Zonara can read. It may be a scan or a picture. You can type the"
        " numbers instead.",
    ),
    Problem.TOO_SLOW: (504, "This PDF took too long to read. Try one with fewer pages."),
    Problem.TOO_MUCH_MEMORY: (
        422,
        "This PDF is too complex for Zonara. Export a simpler copy, or type the numbers instead.",
    ),
    Problem.CRASHED: (
        422,
        "Zonara had to stop reading this PDF. It may be damaged or too complex. Export it again, or"
        " type the numbers instead.",
    ),
    Problem.BUSY: (503, "Zonara is reading other PDFs right now. Try again in a minute."),
    Problem.FAILED: (500, "Something went wrong while reading this PDF. Type the numbers instead."),
}


class Refused(Exception):
    """The file cannot be read. The message is safe to show, and says nothing about the server."""

    request_id = ""  # the API adds it, to find the line in the log

    def __init__(self, problem: Problem):
        self.problem = problem
        self.status, self.message = EXPLAINED[problem]
        super().__init__(self.message)


# A picture must be inside the reply, so that no address can be slipped in.
Picture = Annotated[str, Field(pattern=r"^data:image/png;base64,[A-Za-z0-9+/]+=*$")]


class PageState(StrEnum):
    """Could the words on a page be read? Nothing here reads a picture of words."""

    READ = "read"
    NO_TEXT = "no_text"  # a scan, a picture, or a drawing with its letters saved as lines
    LITTLE_TEXT = "little_text"  # the same, with a few typed words such as a page number
    SOME_LETTERS = "some_letters"  # words, and also letters that come out as codes
    BLANK = "blank"


class PlanReading(BaseModel):
    prediction: Prediction
    pages: list[PageState]  # one for each page, in order
    # For each field, one picture for each mention, in the same order. None means words only.
    pictures: dict[str, list[Picture | None]]

    def has_words(self) -> bool:
        """Can at least one page be read? If not, the worker refuses the PDF."""
        return any(state not in (PageState.NO_TEXT, PageState.BLANK) for state in self.pages)


def read_upload(data: bytes) -> PlanReading:
    """The API calls this through zonara/isolated.py, never directly."""
    check_file(data)
    states = _check_inside(data)
    try:
        segments, pages = read_text(data)
    except UnreadablePdf:  # only letters without a meaning. Everything else was checked above
        segments, pages = [], len(states)
        states = [s if s == PageState.BLANK else PageState.NO_TEXT for s in states]
    output = read_segments(segments)
    prediction = Prediction(
        reader=READER_NAME, pages=pages, fields=output.fields, special_cases=output.special_cases
    )
    pictures = _pictures(data, prediction)
    return PlanReading(prediction=prediction, pages=states, pictures=pictures)


def check_file(data: bytes | bytearray) -> None:
    """The checks that do not open the file. The name of a file proves nothing, so look inside."""
    if not data:
        raise Refused(Problem.EMPTY)
    if len(data) > MAX_BYTES:
        raise Refused(Problem.TOO_LARGE)
    if b"%PDF-" not in data[:1024]:
        raise Refused(Problem.NOT_A_PDF)


def _check_inside(data: bytes) -> list[PageState]:
    with _pdfium_lock:
        try:
            pdf = pdfium.PdfDocument(data)
        except pdfium.PdfiumError as error:
            password = error.err_code == raw.FPDF_ERR_PASSWORD
            raise Refused(Problem.PASSWORD if password else Problem.DAMAGED) from error
        try:
            if len(pdf) > MAX_PAGES:
                raise Refused(Problem.TOO_MANY_PAGES)
            characters = 0
            states = []
            for page in pdf:
                text = page.get_textpage()
                characters += text.count_chars()
                if characters > MAX_CHARACTERS:
                    raise Refused(Problem.TOO_MUCH_TEXT)
                states.append(_state_of(page, text.get_text_range()))
        except pdfium.PdfiumError as error:
            raise Refused(Problem.DAMAGED) from error
        finally:
            pdf.close()
    if not characters:
        raise Refused(Problem.NO_TEXT)
    return states


def _state_of(page: pdfium.PdfPage, text: str) -> PageState:
    # A font without a list of its letters gives codes that cannot be printed, and not words.
    if is_mostly_codes(text):
        return PageState.NO_TEXT
    letters = sum(letter.isprintable() and not letter.isspace() for letter in text)
    codes = sum(unicodedata.category(letter) == "Cc" and not letter.isspace() for letter in text)
    with_words = PageState.SOME_LETTERS if codes >= MANY_CODES else PageState.READ
    if letters >= LITTLE_TEXT:
        return with_words
    left, bottom, right, top = page.get_cropbox()
    covered = lines = 0
    for thing in page.get_objects(max_depth=1):
        inside = [thing.type]
        if thing.type == raw.FPDF_PAGEOBJ_FORM:  # a group of things. Only its own place is known
            inside = [part.type for part in page.get_objects(form=thing, level=1)]
        lines += inside.count(raw.FPDF_PAGEOBJ_PATH) + inside.count(raw.FPDF_PAGEOBJ_SHADING)
        if raw.FPDF_PAGEOBJ_IMAGE in inside:
            x1, y1, x2, y2 = thing.get_bounds()
            width, height = min(x2, right) - max(x1, left), min(y2, top) - max(y1, bottom)
            covered += max(width, 0) * max(height, 0)
        if not letters and (lines or covered):
            return PageState.NO_TEXT
        if lines >= MANY_LINES or covered >= LARGE_PICTURE * (right - left) * (top - bottom):
            return PageState.LITTLE_TEXT
    return with_words if letters else PageState.BLANK


# Pictures of the page, so that the user can see where a value came from


def _pictures(data: bytes, prediction: Prediction) -> dict[str, list[str | None]]:
    stop = time.monotonic() + PICTURE_SECONDS
    left = MAX_PICTURES
    found: dict[str, list[str | None]] = {}
    with _pdfium_lock:
        pdf = pdfium.PdfDocument(data)
        try:
            for name, field in prediction.fields.items():
                found[name] = []
                for mention in field.reading.mentions if field.reading else []:
                    picture = None
                    if left and mention.boxes and time.monotonic() < stop:
                        picture = _picture(pdf[mention.page - 1], mention.boxes[0])
                        left -= 1
                    found[name].append(picture)
        finally:
            pdf.close()
    return found


def _picture(page: pdfium.PdfPage, box: Box) -> str | None:
    """The part of the page around a value, with a frame around the value itself."""
    width, height = page.get_size()
    left, top, right, bottom = _on_screen(page, box)
    # Most labels stand to the left of their value, or before it when the words run up or down.
    size = max(min(bottom - top, right - left), 1)
    before, beside, after = 28 * size, 3 * size, 5 * size
    if bottom - top > 1.5 * (right - left):
        view = (left - 2 * beside, top - before / 2, right + 2 * beside, bottom + before / 2)
    else:
        view = (left - before, top - beside, right + after, bottom + beside)
    view = (max(view[0], 0), max(view[1], 0), min(view[2], width), min(view[3], height))
    if view[0] >= view[2] or view[1] >= view[3]:
        return None  # the text is outside the visible page
    scale = min(PICTURE_WIDTH / (view[2] - view[0]), 6)
    try:
        bitmap = page.render(
            scale=scale, crop=(view[0], height - view[3], width - view[2], view[1]), grayscale=True
        )
    except (pdfium.PdfiumError, ValueError):
        return None
    image = bitmap.to_pil().convert("RGB")
    frame = [
        (left - view[0]) * scale - 5,
        (top - view[1]) * scale - 3,
        (right - view[0]) * scale + 5,
        (bottom - view[1]) * scale + 3,
    ]
    ImageDraw.Draw(image).rectangle(frame, outline=(179, 40, 15), width=3)
    # Cut off an empty margin, so that the words are larger on a phone.
    ink = ImageOps.invert(image.convert("L")).point(lambda shade: 255 * (shade > 60)).getbbox()
    if ink:
        image = image.crop((max(ink[0] - 20, 0), 0, min(ink[2] + 20, image.width), image.height))
    png = io.BytesIO()
    image.quantize(32).save(png, "PNG")
    return "data:image/png;base64," + base64.b64encode(png.getvalue()).decode()


def _on_screen(page: pdfium.PdfPage, box: Box) -> tuple[float, float, float, float]:
    """Text boxes count from the bottom left of the unturned sheet. Pictures count from the top left
    of the page as people see it."""
    fine = 100  # the library only returns whole numbers
    width, height = (round(side * fine) for side in page.get_size())
    corners = []
    for x, y in ((box[0], box[1]), (box[2], box[3])):
        across, down = c_int(), c_int()
        raw.FPDF_PageToDevice(page, 0, 0, width, height, 0, x, y, byref(across), byref(down))
        corners.append((across.value / fine, down.value / fine))
    (x1, y1), (x2, y2) = corners
    return min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)
