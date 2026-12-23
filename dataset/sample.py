"""Pick ten random training applications, and put them in one PDF with their answers to check.

    python -m dataset.sample --out check.pdf

Five come from all 2,000. The other five come from the ones with something difficult, so that the
ten are never only easy ones. Another --seed gives another ten.
"""

import argparse
import random
from datetime import date
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

from zonara.plan_schema import FIELDS, Document, State

from .make import OUTPUT

EVERYDAY = {"missing fields", "competing numbers", "repeated values"}
MARGIN, WIDTH = 40, letter[0] - 80


def choose(documents: list[Document], seed: int) -> list[Document]:
    rng = random.Random(seed)
    chosen = rng.sample(documents, 5)
    hard = [d for d in documents if set(d.conditions) - EVERYDAY and d not in chosen]
    return sorted(chosen + rng.sample(hard, 5), key=lambda document: document.id)


def rows(document: Document) -> list[tuple[str, str, list]]:
    """What a person should see for each field, and the boxes to number on the page."""
    found: list[tuple[str, str, list]] = []
    for name, reading in document.fields.items():
        field = FIELDS[name]
        words = [f"“{m.text}” on page {m.page}" for m in reading.mentions if m.text]
        written, unit = " and ".join(words), f" {field.unit}" if field.unit else ""
        saved = f"Saved as {_plain(reading.value)}{unit}." if reading.value is not None else ""
        answer = {
            State.STATED: f"{written}. {saved}",
            State.APPROXIMATE: f"{written}. {saved} The document says it is approximate.",
            State.RANGE: f"{written}. Saved as a range, not as one value.",
            State.CONFLICTING: f"{written}. These differ, so no value is saved.",
            State.AMBIGUOUS: f"Unclear. {written} could be this or another field.",
            State.ILLEGIBLE: "Scribbled over, so it cannot be read.",
            State.ABSENT: "Not in the document.",
        }[reading.state]
        found.append((field.meaning, answer, reading.mentions))
    cases = document.special_cases
    if cases.state == "absent":
        answer = "Not in the document."
    else:
        answer = (
            "The document says none apply." if not cases.value else "; ".join(cases.value) + "."
        )
    found.append(("Special cases", answer, cases.mentions))
    return found


def _plain(value) -> str:
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, date):
        return f"{value:%B} {value.day}, {value.year}"
    return f"{value:,.10g}"


class Page:
    def __init__(self):
        self.data = BytesIO()
        self.canvas = Canvas(self.data, pagesize=letter)
        self.y = letter[1] - 50

    def line(self, words, size=9.5, bold=False, x=MARGIN, gap=5.0):
        font = "Helvetica-Bold" if bold else "Helvetica"
        line = ""
        for word in words.split(" "):
            if stringWidth(f"{line} {word}", font, size) > MARGIN + WIDTH - x and line:
                self._draw(x, line, font, size)
                line = word
            else:
                line = f"{line} {word}".strip()
        self._draw(x, line, font, size)
        self.y -= gap

    def _draw(self, x, line, font, size):
        self.canvas.setFont(font, size)
        self.canvas.drawString(x, self.y, line)
        self.y -= size * 1.25

    def box(self, x=MARGIN):
        self.canvas.rect(x, self.y - 1.5, 9, 9)

    def pages(self):
        self.canvas.showPage()
        self.canvas.save()
        return PdfReader(self.data).pages


def cover(documents: list[Document], seed: int) -> Page:
    page = Page()
    page.line("Check ten practice applications", 18, bold=True, gap=10)
    page.line(
        "These are ten of the 2,000 made-up applications, picked at random (seed "
        f"{seed}). Five come from all of them, and five from the ones with something difficult."
    )
    page.line("For each application", 12, bold=True)
    for number, words in enumerate(
        [
            "Look at the application pages. Red numbers show where each answer is.",
            "Turn to its answers page. For each number, compare the answer with the words on the page.",
            'Where the answer says "Not in the document", look for the value yourself.',
            "Tick the box if it is right. Circle the number if it is wrong.",
        ],
        1,
    ):
        page.line(f"{number}. {words}")
    page.line("How to report a mistake", 12, bold=True)
    page.line("Write one line in the thread for each mistake, with these three parts:")
    page.line(
        "Application TR-0000, answer 9. The page says 24 ft. The answer says 26 ft.", bold=True
    )
    page.line(
        "Many values break the city's rules or look odd, because the numbers are random. That is "
        "fine. Only report an answer that does not match the page."
    )
    page.line("The ten applications", 12, bold=True)
    for document in documents:
        page.box()
        hard = ", ".join(document.conditions) or "nothing difficult"
        page.line(f"{document.id}, {document.layout} layout: {hard}", x=MARGIN + 16)
    return page


def answers(document: Document) -> Page:
    page = Page()
    page.line(f"Answers for {document.id}", 15, bold=True)
    page.line(f"Difficulties: {', '.join(document.conditions) or 'none'}.", gap=10)
    for number, (meaning, answer, _) in enumerate(rows(document), 1):
        page.box()
        page.line(f"{number}. {meaning}", 9, bold=True, x=MARGIN + 16, gap=0)
        page.line(answer, 9.5, x=MARGIN + 28, gap=5)
    page.line("Total wrong: ______", 11, bold=True)
    return page


def numbered(document: Document, folder: Path) -> list:
    """The application, with a small red number beside each answer."""
    pages = list(PdfReader(folder / "pdfs" / f"{document.id}.pdf").pages)
    layers: list[list] = [[] for _ in pages]
    for number, (_, _, mentions) in enumerate(rows(document), 1):
        for mention in mentions:
            layers[mention.page - 1].append((number, mention.boxes))
    for page, marks in zip(pages, layers, strict=True):
        size = (float(page.mediabox.width), float(page.mediabox.height))
        data = BytesIO()
        canvas = Canvas(data, pagesize=size)
        canvas.setStrokeColorRGB(0.8, 0, 0)
        canvas.setFillColorRGB(0.8, 0, 0)
        canvas.setLineWidth(0.6)
        used: dict[tuple, int] = {}
        for number, boxes in marks:
            for left, bottom, right, top in boxes:
                canvas.rect(left - 1, bottom, right - left + 2, top - bottom)
            left, bottom, right, top = boxes[0]
            shift = used[boxes[0]] = used.get(boxes[0], -1) + 1  # one value for two fields
            canvas.setFont("Helvetica-Bold", 6.5)
            canvas.drawString(right + 2 + shift * 9, top - 3, str(number))
        canvas.showPage()
        canvas.save()
        page.merge_page(PdfReader(data).pages[0])
    return pages


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=random.SystemRandom().randrange(10**6))
    parser.add_argument("--out", type=Path, default=OUTPUT / "check.pdf")
    options = parser.parse_args()

    folder = OUTPUT / "train"
    lines = (folder / "answers.jsonl").read_text(encoding="utf-8").splitlines()
    chosen = choose([Document.model_validate_json(line) for line in lines], options.seed)
    writer = PdfWriter()
    for page in cover(chosen, options.seed).pages():
        writer.add_page(page)
    for document in chosen:
        first = len(writer.pages)
        for page in [*numbered(document, folder), *answers(document).pages()]:
            writer.add_page(page)
        writer.add_outline_item(document.id, first)
    writer.write(options.out)
    print(f"Wrote {options.out} with seed {options.seed}: {', '.join(d.id for d in chosen)}")


if __name__ == "__main__":
    main()
