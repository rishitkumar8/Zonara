"""Draws text on PDF pages, and records the place of every answer."""

import random
from collections.abc import Callable
from io import BytesIO
from math import cos, radians, sin
from pathlib import Path

import pypdfium2 as pdfium
import reportlab
from PIL import Image, ImageFilter
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

FONTS = {
    "Helvetica": "Helvetica-Bold",
    "Times-Roman": "Times-Bold",
    "Courier": "Courier-Bold",
    "Vera": "VeraBd",
}
for name in ("Vera", "VeraBd"):  # these come with ReportLab
    pdfmetrics.registerFont(TTFont(name, Path(reportlab.__file__).parent / "fonts" / f"{name}.ttf"))

SMUDGE = 46  # the width of a value that cannot be read

Mark = tuple  # (mention, text). The mention gets a box where the text is drawn.
Part = str | Mark


class Sheet:
    """A PDF with a writing position. New pages start by themselves when a page is full."""

    def __init__(self, path: Path, size, font: str, title: str, rng: random.Random):
        # invariant leaves out the creation time, so the same seed gives the same file.
        self.pdf = Canvas(str(path), pagesize=size, invariant=True)
        self.pdf.setTitle(title)
        self.size, self.font, self.rng = size, font, rng
        self.page = 1
        self.margin = 48
        self.bottom = 46
        self.top = size[1] - 48
        self.y = self.top
        self.decorate: Callable[[], None] = lambda: None  # draws the header and footer

    def width_of(self, parts: list[Part], size, bold=False) -> float:
        font = FONTS[self.font] if bold else self.font
        return sum(
            SMUDGE if _words(part) is None else stringWidth(_words(part), font, size)
            for part in parts
        )

    def text(self, x, y, parts, size=10.0, bold=False, center=False) -> None:
        parts = [parts] if isinstance(parts, (str, tuple)) else parts
        font = FONTS[self.font] if bold else self.font
        if center:
            x -= self.width_of(parts, size, bold) / 2
        for part in parts:
            words, width = _words(part), self.width_of([part], size, bold)
            if words is None:
                self._smudge(x, y, width, size)
            else:
                self.pdf.setFont(font, size)
                self.pdf.drawString(x, y, words)
            if isinstance(part, tuple) and part[0] is not None:
                part[0].page = self.page
                box = (x, y - size * 0.25, x + width, y + size * 0.8)
                part[0].boxes.append(tuple(round(number, 1) for number in box))
            x += width

    def fit(self, x, y, parts, width, size, bold=False) -> None:
        """Use smaller letters if needed. Cutting a label short could change its meaning."""
        parts = [parts] if isinstance(parts, (str, tuple)) else parts
        while self.width_of(parts, size, bold) > width and size > 4.5:
            size -= 0.25
        self.text(x, y, parts, size, bold)

    def _smudge(self, x, y, width, size) -> None:
        """Scribble instead of the value. The value is not in the file at all."""
        self.pdf.saveState()
        self.pdf.setLineWidth(size * 0.35)
        self.pdf.setStrokeGray(0.35)
        path = self.pdf.beginPath()
        path.moveTo(x + 2, y + size * 0.3)
        for step in range(1, 9):
            path.lineTo(x + 2 + step * (width - 6) / 8, y + size * self.rng.uniform(0, 0.6))
        self.pdf.drawPath(path)
        self.pdf.restoreState()

    def need(self, height) -> None:
        if self.y - height < self.bottom:
            self.next_page()

    def next_page(self) -> None:
        self.pdf.showPage()
        self.page += 1
        self.y = self.top
        self.decorate()

    def paragraph(self, x, parts, width, size=10.0, leading=1.5) -> None:
        """Wrap parts between spaces. A value stays on one line. A longer answer, such as a sentence
        about a special case, can wrap, and then it has one box for each line."""
        lines = self._wrap(parts, width, size)
        self.need(len(lines) * size * leading)
        for line in lines:
            self.text(x, self.y, line, size)
            self.y -= size * leading

    def _wrap(self, parts, width, size) -> list[list[Part]]:
        pieces = []
        for part in parts:
            words = _words(part)
            whole = isinstance(part, tuple) and (words is None or len(words) < 40)
            for index, word in enumerate([words] if whole or words is None else words.split(" ")):
                if index:
                    pieces.append((part[0], " ") if isinstance(part, tuple) else " ")
                if word != "":
                    pieces.append((part[0], word) if isinstance(part, tuple) else word)
        lines: list[list[Part]] = []
        line: list[Part] = []
        used = 0.0
        for piece in pieces:
            piece_width = self.width_of([piece], size)
            punctuation = isinstance(piece, str) and not piece[0].isalnum() and piece != " "
            if used + piece_width > width and line and not punctuation:
                lines.append(line)
                line, used = [], 0.0
            if _words(piece) == " " and not line:
                continue
            line.append(piece)
            used += piece_width
        return [_join(line) for line in [*lines, line] if line]

    def save(self) -> None:
        self.pdf.showPage()
        self.pdf.save()


def _words(part: Part) -> str | None:
    return part if isinstance(part, str) else part[1]


def _join(line: list[Part]) -> list[Part]:
    """Join neighboring words of one answer, and drop a space at the end."""
    while line and _words(line[-1]) == " ":
        line = line[:-1]
    joined: list[Part] = []
    for piece in line:
        last = joined[-1] if joined else None
        if isinstance(piece, tuple) and isinstance(last, tuple) and last[0] is piece[0]:
            joined[-1] = (piece[0], last[1] + piece[1])
        elif isinstance(piece, str) and isinstance(last, str):
            joined[-1] = last + piece
        else:
            joined.append(piece)
    return joined


def scan(path: Path, title: str, mentions: list, rng: random.Random) -> None:
    """Replace the pages with slightly turned, noisy gray pictures, like a poor scan. There is no
    text left to copy. The boxes are turned in the same way."""
    source = pdfium.PdfDocument(path.read_bytes())
    pictures = []
    for index in range(len(source)):
        page = source[index]
        size, angle = page.get_size(), rng.uniform(-1.5, 1.5)
        picture = page.render(scale=110 / 72, grayscale=True).to_pil().convert("L")
        picture = picture.filter(ImageFilter.GaussianBlur(rng.uniform(0.4, 0.9)))
        noise = Image.frombytes("L", picture.size, rng.randbytes(picture.width * picture.height))
        picture = Image.blend(picture, noise, rng.uniform(0.08, 0.2))
        picture = picture.rotate(angle, resample=Image.Resampling.BILINEAR, fillcolor=225)
        pictures.append((picture, size, angle))
    source.close()

    canvas = Canvas(str(path), invariant=True)
    canvas.setTitle(title)
    for picture, size, _ in pictures:
        jpeg = BytesIO()
        picture.save(jpeg, "JPEG", quality=45)
        jpeg.seek(0)
        canvas.setPageSize(size)
        canvas.drawImage(ImageReader(jpeg), 0, 0, *size)
        canvas.showPage()
    canvas.save()
    for mention in mentions:
        _, size, angle = pictures[mention.page - 1]
        mention.boxes = [_turn(box, size, angle) for box in mention.boxes]


def _turn(box, size, angle):
    cx, cy, c, s = size[0] / 2, size[1] / 2, cos(radians(angle)), sin(radians(angle))
    corners = [(x - cx, y - cy) for x in (box[0], box[2]) for y in (box[1], box[3])]
    xs = [cx + x * c - y * s for x, y in corners]
    ys = [cy + x * s + y * c for x, y in corners]
    return tuple(round(n, 1) for n in (min(xs), min(ys), max(xs), max(ys)))
