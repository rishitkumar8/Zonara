"""Check what makes an architect's drawing harder to read. See docs/real-plan-reading.md."""

import io
import random
import time

import pytest
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen.canvas import Canvas

from zonara.candidates import Rows, find_candidates
from zonara.pattern_reader import read_pdf, read_with_patterns
from zonara.pdf_text import Segment, UnreadablePdf, read_text
from zonara.plan_schema import CannotConvert, Kind, convert
from zonara.prediction import Status
from zonara.upload import read_upload

SHEET = (1224, 792)
PLAN = [
    ("Lot size", "5,000 SF"),
    ("DADU floor area", "800 SF"),
    ("DADU height", "18'-6 1/2\""),
    ("Rear setback", "7 ft"),
]
VALUES = {
    "lot_sqft": 5000,
    "cottage_sqft": 800,
    "height_ft": pytest.approx(18.5417, abs=0.001),
    "rear_setback_ft": 7,
}


def drawing(draw, size=SHEET) -> bytes:
    file = io.BytesIO()
    page = Canvas(file, pagesize=size)
    page.setFont("Helvetica", 10)
    draw(page)
    page.save()
    return file.getvalue()


def table(page, left=60, top=700, lines=PLAN):
    for row, (label, value) in enumerate(lines):
        page.drawString(left, top - 30 * row, label)
        page.drawString(left + 200, top - 30 * row, value)


def saved_sideways(turns: int, draw=table) -> bytes:
    """The page looks the same on the screen, but its letters are turned inside the file."""
    width, height = SHEET
    start = {0: (0, 0), 1: (height, 0), 2: (width, height), 3: (0, width)}[turns]

    def turned(page):
        page.translate(*start)
        page.rotate(90 * turns)
        draw(page)

    data = drawing(turned, SHEET if turns % 2 == 0 else (height, width))
    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(data)))
    writer.pages[0].rotate(90 * turns)
    file = io.BytesIO()
    writer.write(file)
    return file.getvalue()


def texts(data: bytes) -> list[str]:
    return [segment.text for segment in read_text(data)[0]]


def found(data: bytes) -> dict:
    fields = read_pdf(data).fields
    return {name: f.reading.value for name, f in fields.items() if f.status == Status.FOUND}


# Text that is turned


@pytest.mark.parametrize("turns", [0, 1, 2, 3])
def test_a_sheet_that_was_saved_sideways_reads_like_any_other(turns):
    data = saved_sideways(turns)
    assert texts(data) == texts(drawing(table))
    assert found(data) == VALUES


@pytest.mark.parametrize("turns", [0, 1, 2, 3])
def test_each_value_keeps_its_place_on_the_sheet(turns):
    data = saved_sideways(turns)
    page = PdfReader(io.BytesIO(data)).pages[0].mediabox
    for mentions in (f.reading.mentions for f in read_pdf(data).fields.values() if f.reading):
        for mention in mentions:
            left, bottom, right, top = mention.boxes[0]
            assert 0 <= left < right <= page.width and 0 <= bottom < top <= page.height
            assert (right - left > top - bottom) == (turns % 2 == 0)
    assert all(p for pictures in read_upload(data).pictures.values() for p in pictures)


def test_words_that_run_up_the_side_are_words():
    def draw(page):
        page.saveState()
        page.translate(300, 200)
        page.rotate(90)
        page.drawString(0, 0, "DADU HEIGHT")
        page.drawString(0, 12, "19'-6\"")
        page.restoreState()
        page.drawString(320, 220, "NORTH ELEVATION")

    data = drawing(draw)
    assert sorted(texts(data)) == ["19'-6\"", "DADU HEIGHT", "NORTH ELEVATION"]
    assert found(data) == {"height_ft": 19.5}


def test_words_in_different_directions_never_explain_each_other():
    def draw(page):
        page.drawString(300, 200, "DADU HEIGHT")
        page.translate(310, 214)
        page.rotate(90)
        page.drawString(0, 0, "19'-6\"")

    assert "height_ft" not in found(drawing(draw))


# Letters that are placed one by one


def test_letters_that_are_placed_one_by_one():
    def draw(page):
        for row, words in enumerate(("DADU HEIGHT: 17 FT", "LOT SIZE: 5,000 SF")):
            x = 60
            for letter in words:
                page.drawString(x, 700 - 30 * row, letter)
                x += page.stringWidth(letter, "Helvetica", 10)

    assert texts(drawing(draw)) == ["DADU HEIGHT: 17 FT", "LOT SIZE: 5,000 SF"]


def test_columns_stay_apart():
    def draw(page):
        table(page, 60)
        page.drawString(700, 700, "Window height")
        page.drawString(900, 700, "4'-0\"")

    assert found(drawing(draw)) == VALUES


# Fractions


@pytest.mark.parametrize(
    ("words", "inches"),
    [("19'-11 7/16\"", 239.4375), ('7 1/4"', 7.25), ("7-1/2 in", 7.5), ("12’ - 5½”", 149.5)],
)
def test_inches_with_a_fraction(words, inches):
    assert convert(Kind.LENGTH, words).value == pytest.approx(inches / 12)


def test_a_fraction_that_cannot_be_right_is_refused():
    with pytest.raises(CannotConvert):
        convert(Kind.LENGTH, '7 9/4"')


def test_a_fraction_with_one_number_above_the_other():
    def draw(page):
        page.drawString(60, 700, "DADU height")
        page.drawString(260, 700, "15'-7")
        x = 260 + page.stringWidth("15'-7", "Helvetica", 10) + 1
        page.setFont("Helvetica", 6)
        page.drawString(x, 704, "1")
        page.drawString(x + 3.5, 699, "4")
        page.setFont("Helvetica", 10)
        page.drawString(x + 7.5, 700, '"')

    # Before, this was 15 ft and 714 inches.
    assert "15'-7 1/4\"" in texts(drawing(draw))
    assert found(drawing(draw)) == {"height_ft": pytest.approx(15.6042, abs=0.001)}


# Numbers on a drawing that are not answers


@pytest.mark.parametrize(
    "line",
    [
        'BUILDING SCALE 1/4" = 1\'-0"',
        'DADU ELEVATION HEIGHT 1/4" = 1\'-0"',
        'CONCRETE SLAB ON GRADE 4"',
        '1" AIR GAP',
        'MAX STEP HEIGHT 7"',
        "CLR HEIGHT: 8'",
        "AVE GRADE 351.2'",
        "REQUIRED REAR YARD = 22.18'",
        "HEIGHT LIMIT 23'-0\"",
        "ADU LEVEL 1",
        "AVG GRADE 9'-6\"",
        "ACCESS OF 140 FT OR LESS FROM THE FRONT",
        "LOT SIZE >/= 5,000 SF",
        "(E) RESIDENCE HEIGHT 24'-0\"",
        "THE BUILDING SHALL BE 10 FT FROM THE SIDE LOT LINE",
        "SURFACES AWAY FROM THE BUILDING SLOPE FOR A MINIMUM OF 10 FEET FROM THE FRONT",
        "(2) WINDOWS IN BEDROOMS ARE EXITS",
        "ALL ADU WORK FOLLOWS TITLES 15",
        "DADU: 200 SF GARAGE",
        '30" CLEAR SPACE TO THE SIDE LINE',
    ],
)
def test_a_detail_of_a_drawing_is_not_an_answer(line):
    assert found(drawing(lambda page: page.drawString(60, 700, line))) == {}


def test_a_real_setback_in_inches_is_still_read():
    assert found(drawing(lambda page: page.drawString(60, 700, 'Rear setback: 6"'))) == {
        "rear_setback_ft": 0.5
    }


@pytest.mark.parametrize("line_up", ["drawString", "drawRightString", "drawCentredString"])
def test_a_label_can_line_up_in_three_ways(line_up):
    def draw(page):
        getattr(page, line_up)(400, 700, "OVERALL BLDG HEIGHT")
        getattr(page, line_up)(400, 688, "+15'-6\" A.F.F.")

    data = drawing(draw)
    assert found(data) == {"height_ft": 15.5}
    # The trained model never saw such labels.
    plain = find_candidates(read_text(data)[0], centered_labels=False)
    assert [bool(c.label) for c in plain] == [line_up == "drawString"]


def test_words_far_away_on_the_sheet_are_not_a_label():
    def draw(page):
        page.drawString(60, 700, "DADU height")
        page.drawString(900, 700, "17 ft")

    assert found(drawing(draw)) == {}


# Speed, without missing anything


def made_up_segments(count: int) -> list[Segment]:
    some = random.Random(1)
    found = []
    for _ in range(count):
        left, bottom, size = (
            some.uniform(0, 2000),
            some.uniform(-1500, 1500),
            some.choice((6, 9, 80)),
        )
        edges = ((left, left + 40),)
        side = some.randint(1, 2), some.randint(0, 3)
        found.append(Segment("A", side[0], edges, bottom, bottom + size, side[1]))
    return found


def test_the_row_index_finds_the_same_as_comparing_everything():
    segments = made_up_segments(400)
    segments.append(Segment("B", 1, ((0, 9),), -9000, 9000))  # taller than any band allows
    rows = Rows(segments)
    for one in segments:
        every = [i for i, other in enumerate(segments) if one.same_row(other)]
        assert [i for i, other in rows.near(one) if one.same_row(other)] == every


def test_a_large_drawing_takes_a_short_time():
    # Comparing each of these with all the others takes more than the 10 seconds that a PDF gets.
    segments = made_up_segments(12_000)
    start = time.process_time()
    read_with_patterns(segments)
    assert time.process_time() - start < 5


# Never quiet about what could not be read


def test_letters_without_a_meaning_are_refused(monkeypatch):
    data = drawing(table)
    from pypdfium2 import PdfTextPage

    monkeypatch.setattr(PdfTextPage, "get_text_range", lambda *_: "\x04")
    with pytest.raises(UnreadablePdf, match="cannot be read"):
        read_text(data)


@pytest.mark.parametrize("lost", ["19'-5", "19' - 5", "19'-534\""])
def test_feet_without_their_inches_are_not_a_height(lost):
    def draw(page):
        table(page, lines=[("DADU height", lost), ("Rear setback", "7'-0\"")])

    fields = read_pdf(drawing(draw)).fields
    assert fields["height_ft"].status != Status.FOUND
    assert fields["rear_setback_ft"].reading.value == 7


def test_two_options_are_not_one_answer():
    def draw(page):
        table(page, lines=[("DADU height, option A", "16 ft"), ("DADU height, option B", "22 ft")])

    assert read_pdf(drawing(draw)).fields["height_ft"].status == Status.AMBIGUOUS
