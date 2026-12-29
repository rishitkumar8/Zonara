"""Make the PDFs for the manual tests in docs/upload-tests.md.

    python scripts/make_test_pdfs.py test-pdfs

Everything in them is made up. Files 1 to 4, 11 to 15 and 19 can be read, but 13, 14 and 19 have pages
that are only pictures, and 15 has letters without names. The browser can also make 8 small enough,
and the API must refuse it. Files 5 to 7, 9, 10 and 16 to 18 must be refused.
"""

import argparse
import io
import random
from pathlib import Path

from PIL import Image, ImageDraw
from pypdf import PdfReader, PdfWriter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

NOTE = "MADE-UP PLAN FOR TESTING SOFTWARE. NOT A REAL PROJECT."

CLEAR = [
    ("Date prepared", "March 3, 2026"),
    ("Lot size", "5,000 SF"),
    ("Existing houses", "1"),
    ("Total ADUs after construction", "1"),
    ("DADU bedrooms", "2"),
    ("DADU floor area", "800 SF"),
    ("Total GFA on site", "2,400 SF"),
    ("Lot coverage", "1,700 SF"),
    ("DADU height", "18'-6\""),
    ("Roof slope", "6:12"),
    ("Front setback", "62 ft"),
    ("Side setback, average", "6 ft"),
    ("Side setback, narrowest", "5 ft"),
    ("Rear setback", "7 ft"),
    ("Rear lot line on an alley", "No"),
    ("Separation between buildings", "11 ft"),
]
TWO_VALUES = [
    ("Lot size", "4,800 SF"),
    ("DADU height", "17 ft"),
    ("Rear setback", "5 ft"),
    ("Setback", "6 ft"),
    ("DADU floor area", "760 to 820 SF"),
    ("Front setback", "about 58 ft"),
]
# 30 ft is the neighbor's cottage, and the new one is 17 ft high. Version 1 of the reader chose 30 ft.
NEXT_DOOR = [
    ("Lot size", "6,100 SF"),
    ("Cottage height on the property next door", "30 ft"),
    ("Top of the little house", "17 ft"),
    ("DADU bedrooms", "1"),
    ("Rear setback", "6 ft"),
]
# Nothing says how high the new cottage is, so the reader must not choose.
ONLY_NEXT_DOOR = [
    ("Lot size", "6,100 SF"),
    ("Cottage height on the property next door", "30 ft"),
    ("Rear setback", "6 ft"),
]
OTHER_WORDS = [
    ("How big is our plot?", "5,500 SF"),
    ("Peak of the little place", "16 ft"),
    ("From the back fence", "8 ft"),
    ("Places to sleep", "2"),
]


def pdf(rows=(), notes=(), pages=1) -> bytes:
    file = io.BytesIO()
    canvas = Canvas(file, pagesize=(612, 792), invariant=1)
    for number in range(1, pages + 1):
        canvas.setFont("Helvetica-Bold", 10)
        canvas.drawString(60, 740, NOTE)
        canvas.setFont("Helvetica", 11)
        for row, (label, value) in enumerate(rows):
            canvas.drawString(60, 700 - 26 * row, label)
            canvas.drawString(340, 700 - 26 * row, value)
        for row, note in enumerate(notes):
            canvas.drawString(60, 240 - 20 * row, note)
        canvas.drawString(60, 40, f"Page {number} of {pages}")
        canvas.showPage()
    canvas.save()
    return file.getvalue()


def scan() -> bytes:
    """A page that is only a picture."""
    file = io.BytesIO()
    canvas = Canvas(file, pagesize=(612, 792), invariant=1)
    canvas.drawImage(ImageReader(Image.new("L", (400, 500), 200)), 100, 150)
    canvas.save()
    return file.getvalue()


def scanned_page(canvas: Canvas, rows) -> None:
    """A page that is one picture. A person can read the words in it, and Zonara cannot."""
    picture = Image.new("L", (1224, 1584), 250)
    draw = ImageDraw.Draw(picture)
    for row, (label, value) in enumerate([(NOTE, ""), *rows]):
        draw.text((120, 120 + 60 * row), label, fill=40, font_size=24)
        draw.text((820, 120 + 60 * row), value, fill=40, font_size=24)
    canvas.drawImage(ImageReader(picture), 0, 0, 612, 792)


def text_and_scans() -> bytes:
    """Pages 1 and 3 have text. Pages 2 and 4 are scans."""
    file = io.BytesIO()
    canvas = Canvas(file, pagesize=(612, 792), invariant=1)
    typed = [("Lot size", "5,000 SF"), ("Rear setback", "7 ft")], [("Roof slope", "6:12")]
    pictured = [("DADU height", "18 ft")], [("Front setback", "62 ft")]
    for text, picture in zip(typed, pictured, strict=True):
        canvas.setFont("Helvetica", 11)
        canvas.drawString(60, 740, NOTE)
        canvas.drawString(60, 60, "This page was typed. The next page of this file is a scan of paper.")
        for row, (label, value) in enumerate(text):
            canvas.drawString(60, 700 - 26 * row, label)
            canvas.drawString(340, 700 - 26 * row, value)
        canvas.showPage()
        scanned_page(canvas, picture)
        canvas.showPage()
    canvas.save()
    return file.getvalue()


def scan_with_page_number() -> bytes:
    file = io.BytesIO()
    canvas = Canvas(file, pagesize=(612, 792), invariant=1)
    scanned_page(canvas, CLEAR)
    canvas.drawString(280, 20, "Page 1 of 1")
    canvas.save()
    return file.getvalue()


def letters_without_names(*pages: tuple[list[tuple[str, str]], int]) -> bytes:
    """Each page has rows of text, and a number of letters that only come out as codes."""
    file = io.BytesIO()
    canvas = Canvas(file, pagesize=(612, 792), invariant=1, pageCompression=0)
    for rows, codes in pages:
        canvas.setFont("Helvetica", 11)
        for row, (label, value) in enumerate(rows):
            canvas.drawString(60, 700 - 26 * row, label)
            canvas.drawString(340, 700 - 26 * row, value)
        canvas.drawString(60, 200, "Q" * codes)
        canvas.showPage()
    canvas.save()
    # The same length, so that the PDF stays correct.
    return file.getvalue().replace(b"Q" * 10, b"\x04\x05\x06\x07\x0e" * 2)


def noise(width: int, height: int) -> ImageReader:
    """A picture that cannot be compressed, like a detailed photo. It is the same every time."""
    pixels = random.Random(1).randbytes(width * height * 3)
    return ImageReader(Image.frombytes("RGB", (width, height), pixels))


def large_pictures() -> bytes:
    """Over 4 MB because of a photo beside the text of page 1, and a scan on page 2."""
    file = io.BytesIO()
    canvas = Canvas(file, pagesize=(612, 792), invariant=1)
    photo = noise(1200, 1200)
    canvas.drawString(60, 740, NOTE)
    for row, (label, value) in enumerate(CLEAR):
        canvas.drawString(60, 700 - 26 * row, label)
        canvas.drawString(340, 700 - 26 * row, value)
    canvas.drawImage(photo, 60, 60, 200, 200)
    canvas.showPage()
    canvas.drawImage(photo, 0, 0, 612, 792)
    canvas.save()
    return file.getvalue()


def large_without_pictures() -> bytes:
    """Over 4 MB on the page itself, so removing pictures does not help."""
    file = io.BytesIO()
    canvas = Canvas(file, pagesize=(612, 792), invariant=1, pageCompression=0)
    canvas.drawString(60, 740, NOTE)
    canvas.addLiteral("% " + random.Random(1).randbytes(2_500_000).hex())
    canvas.save()
    return file.getvalue()


def locked() -> bytes:
    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(pdf(CLEAR))))
    writer.encrypt("test", algorithm="RC4-128")
    file = io.BytesIO()
    writer.write(file)
    return file.getvalue()


def files() -> dict[str, bytes]:
    clear = pdf(CLEAR, ["No critical areas, shoreline or protected trees on this lot."])
    return {
        "1-clear.pdf": clear,
        "2-two-values.pdf": pdf(TWO_VALUES, ["The rear setback is 7 ft."]),
        "3-wrong-height.pdf": pdf(NEXT_DOOR),
        "4-other-words.pdf": pdf(OTHER_WORDS),
        "5-scan.pdf": scan(),
        "6-empty.pdf": b"",
        "7-fake.pdf": b"This is a text file with the wrong name.\n" * 20,
        "8-huge.pdf": clear + b"\n%" + b"0" * (30 * 1024 * 1024),
        "9-password-is-test.pdf": locked(),
        "10-damaged.pdf": clear[:400],
        "11-eleven-pages.pdf": pdf(CLEAR, pages=11),
        "12-next-door-only.pdf": pdf(ONLY_NEXT_DOOR),
        "13-text-and-scans.pdf": text_and_scans(),
        "14-scan-with-page-number.pdf": scan_with_page_number(),
        "15-some-letters-lost.pdf": letters_without_names((CLEAR[:6], 40), ([], 60)),
        "16-all-letters-lost.pdf": letters_without_names(([], 40), ([], 60)),
        "17-twenty-one-pages.pdf": pdf(CLEAR, pages=21),
        "18-large-without-pictures.pdf": large_without_pictures(),
        "19-large-pictures.pdf": large_pictures(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    folder.mkdir(parents=True, exist_ok=True)
    for name, data in files().items():
        (folder / name).write_bytes(data)
        print(f"{name}: {len(data):,} bytes")


if __name__ == "__main__":
    main()
