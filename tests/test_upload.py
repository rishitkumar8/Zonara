"""Upload made-up PDFs, and check the values, their places on the page, and every refusal."""

import base64
import io
import os
import tempfile

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from pypdf import PdfReader, PdfWriter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from scripts import make_test_pdfs
from zonara import upload
from zonara.api import app
from zonara.models import Project
from zonara.plan_schema import FIELDS
from zonara.reading import MAX_BYTES, MAX_PAGES
from zonara.upload import EXPLAINED, Problem, read_upload

client = TestClient(app, raise_server_exceptions=False)

PLAN = ["Lot size: 5,000 SF", "Building height: 18'-6\"", "Rear yard: 5 ft", "Rear yard: 7 ft"]


def pdf(lines=PLAN, pages=1, size=(612, 792)) -> bytes:
    file = io.BytesIO()
    canvas = Canvas(file, pagesize=size)
    for _ in range(pages):
        for number, line in enumerate(lines):
            canvas.drawString(72, 700 - 40 * number, line)
        canvas.showPage()
    canvas.save()
    return file.getvalue()


def changed(data: bytes, change) -> bytes:
    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(data)))
    change(writer)
    file = io.BytesIO()
    writer.write(file)
    return file.getvalue()


def refused(data: bytes) -> str:
    response = client.post("/plan", content=data)
    status, message = EXPLAINED[Problem(response.json()["problem"])]
    assert response.status_code == status
    assert response.json()["detail"] == message
    return response.json()["problem"]


# Files that work


def test_each_value_comes_with_its_words_page_and_picture():
    response = client.post("/plan", content=pdf())
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    fields = response.json()["prediction"]["fields"]
    assert set(fields) == set(FIELDS) == set(response.json()["pictures"])
    height = fields["height_ft"]
    assert (height["status"], height["reading"]["value"]) == ("found", 18.5)
    [mention] = height["reading"]["mentions"]
    assert (mention["text"], mention["page"]) == ("18'-6\"", 1)
    assert "Building height" in height["snippets"][0]
    assert "score" not in height  # fixed patterns do not know how sure they are


def test_different_values_are_all_shown_and_none_is_chosen():
    rear = client.post("/plan", content=pdf()).json()["prediction"]["fields"]["rear_setback_ft"]
    assert rear["status"] == "ambiguous"
    assert rear["reading"]["value"] is None
    assert [m["value"] for m in rear["reading"]["mentions"]] == [5, 7]


def test_a_field_that_is_not_on_the_page_has_no_value():
    body = client.post("/plan", content=pdf()).json()
    assert body["prediction"]["fields"]["bedrooms"]["status"] == "not found"
    assert body["pictures"]["bedrooms"] == []


def picture(data: bytes, name: str) -> Image.Image:
    [found] = read_upload(data).pictures[name]
    return Image.open(io.BytesIO(base64.b64decode(found.split(",")[1]))).convert("RGB")


def crop_pages(writer):
    for page in writer.pages:
        page.cropbox.lower_left = (30, 30)


@pytest.mark.parametrize("change", [lambda w: None, crop_pages, lambda w: w.pages[0].rotate(90)])
def test_the_frame_is_around_the_value(change):
    """There is ink inside the frame, and none after it, also on cropped and turned pages."""
    data = changed(pdf(["Lot size: 5,000 SF"]), change)
    image = picture(data, "lot_sqft")
    red = [
        (x, y)
        for x in range(image.width)
        for y in range(image.height)
        if (p := image.getpixel((x, y)))[0] > 150 and p[1] < 90
    ]
    left, right = min(x for x, _ in red), max(x for x, _ in red)
    top, bottom = min(y for _, y in red), max(y for _, y in red)
    inside = image.crop((left + 4, top + 4, right - 3, bottom - 3)).convert("L")
    assert inside.getextrema()[0] < 80  # the value
    beyond = max(right, 0) + 4
    if beyond < image.width:  # nothing follows the value on this line
        after = image.crop((beyond, top, image.width, bottom)).convert("L")
        assert after.getextrema()[0] > 200


def test_every_found_value_fits_the_form():
    values = {
        name: field["reading"]["value"]
        for name, field in client.post("/plan", content=pdf())
        .json()["prediction"]["fields"]
        .items()
        if field["status"] == "found"
    }
    assert Project(**values).lot_sqft == 5000


# Files that do not


def test_an_empty_file():
    assert refused(b"") == "empty"


def test_a_file_that_is_too_large():
    assert refused(b"%PDF-1.7" + b"0" * MAX_BYTES) == "too_large"


@pytest.mark.parametrize("data", [b"not a pdf", b"\x89PNG\r\n\x1a\n" + b"0" * 50, b"PK\x03\x04"])
def test_a_file_that_is_not_a_pdf(data):
    assert refused(data) == "not_a_pdf"


@pytest.mark.parametrize("data", [b"%PDF-1.7\nnothing here", pdf()[:300]])
def test_a_damaged_pdf(data):
    assert refused(data) == "damaged"


def test_a_pdf_with_a_password():
    assert refused(changed(pdf(), lambda w: w.encrypt("secret", algorithm="RC4-128"))) == "password"


def test_too_many_pages():
    assert refused(pdf(pages=MAX_PAGES + 1)) == "too_many_pages"


def test_a_scan_has_no_text():
    assert refused(pdf([])) == "no_text"


def test_too_much_text():
    assert refused(pdf(["word " * 1500] * 10)) == "too_much_text"


# Pages that are only pictures


def words(count: int, at=700):
    """Lines of text, with this many visible letters together."""

    def draw(canvas):
        for start in range(0, count, 50):
            canvas.drawString(60, at - start / 4, "x" * min(50, count - start))

    return draw


def image(left, bottom, width, height):
    picture = ImageReader(Image.new("L", (60, 80), 200))
    return lambda canvas: canvas.drawImage(picture, left, bottom, width, height)


def lines(count: int):
    def draw(canvas):
        for number in range(count):
            canvas.line(40, 40 + number % 700, 500, 40 + (number * 7) % 700)

    return draw


def tiles(canvas):
    """Some scanners save one page as several strips."""
    for strip in range(8):
        image(0, 99 * strip, 612, 99)(canvas)


def in_a_group(draw, name="group"):
    def grouped(canvas):
        canvas.beginForm(name)
        draw(canvas)
        canvas.endForm()
        canvas.doForm(name)

    return grouped


def drawn(*pages) -> bytes:
    file = io.BytesIO()
    canvas = Canvas(file, pagesize=(612, 792))
    for page in pages:
        for draw in page:
            draw(canvas)
        canvas.showPage()
    canvas.save()
    return file.getvalue()


SCAN = image(0, 0, 612, 792)
TYPED = words(300)
PAGES = {
    "text": ([TYPED], "read"),
    "a short text page": ([words(15)], "read"),
    "text and a small photo": ([TYPED, image(60, 60, 150, 150)], "read"),
    "text on a full-page picture": ([SCAN, TYPED], "read"),
    "a drawing with words": ([lines(3000), TYPED], "read"),
    "a scan": ([SCAN], "no_text"),
    "a scan in strips": ([tiles], "no_text"),
    "a scan in a group": ([in_a_group(SCAN)], "no_text"),
    "a scan in a group in a group": ([in_a_group(in_a_group(SCAN, "inner"))], "no_text"),
    "a drawing with its letters as lines": ([lines(300)], "no_text"),
    "a scan with a page number": ([SCAN, words(8, at=20)], "little_text"),
    "a scan with a stamp": ([SCAN, words(51, at=20)], "little_text"),
    "strips with a page number": ([tiles, words(8, at=20)], "little_text"),
    "a group with a page number": ([in_a_group(SCAN), words(8, at=20)], "little_text"),
    "a large photo with a title": ([image(0, 150, 612, 500), words(12)], "little_text"),
    "a drawing as lines with a page number": ([lines(600), words(8, at=20)], "little_text"),
    "a blank page": ([], "blank"),
}


@pytest.mark.parametrize("name", PAGES)
def test_each_page_is_checked(name):
    page, state = PAGES[name]
    response = client.post("/plan", content=drawn([TYPED], page))
    assert response.status_code == 200
    assert response.json()["pages"] == ["read", state]


def test_the_affected_pages_are_named_in_order():
    data = drawn([TYPED], [SCAN], [TYPED], [SCAN, words(8)], [TYPED])
    states = client.post("/plan", content=data).json()["pages"]
    assert states == ["read", "no_text", "read", "little_text", "read"]


def test_letters_without_names_do_not_count_as_words():
    """Some fonts do not say which letter each drawing is, so only codes come out."""
    file = io.BytesIO()
    canvas = Canvas(file, pagesize=(612, 792), pageCompression=0)
    canvas.drawString(60, 700, "QQQQ")
    canvas.save()
    data = file.getvalue()
    assert data.count(b"QQQQ") == 1
    assert read_upload(data).pages == ["read"]
    assert read_upload(data.replace(b"QQQQ", b"\x01\x02\x03\x04")).pages == ["no_text"]


def test_a_pdf_of_only_scans_is_still_refused():
    assert refused(drawn([SCAN])) == "no_text"
    assert refused(drawn([SCAN], [SCAN], [])) == "no_text"


@pytest.mark.parametrize(("letters", "state"), [(99, "little_text"), (100, "read")])
def test_the_limit_for_little_text(letters, state):
    assert read_upload(drawn([SCAN, words(letters)])).pages == [state]


@pytest.mark.parametrize(("height", "state"), [(390, "read"), (400, "little_text")])
def test_the_limit_for_a_large_picture(height, state):
    assert read_upload(drawn([image(0, 0, 612, height), words(20)])).pages == [state]


def test_a_picture_outside_the_page_does_not_count():
    data = drawn([image(700, 0, 612, 792), words(20)])
    assert read_upload(data).pages == ["read"]


def test_a_page_with_very_many_lines_stays_inside_the_limits():
    response = client.post("/plan", content=drawn([lines(100_000), words(8)]))
    assert (response.status_code, response.json()["pages"]) == (200, ["little_text"])


def test_the_numbers_on_the_readable_pages_are_still_found():
    reading = read_upload(make_test_pdfs.files()["13-text-and-scans.pdf"])
    assert reading.pages == ["read", "no_text", "read", "no_text"]
    fields = reading.prediction.fields.items()
    values = {name: field.reading.value for name, field in fields if field.status == "found"}
    assert values == {"lot_sqft": 5000, "rear_setback_ft": 7, "roof_rise_per_12": 6}
    stamped = read_upload(make_test_pdfs.files()["14-scan-with-page-number.pdf"])
    assert stamped.pages == ["little_text"]
    assert {field.status for field in stamped.prediction.fields.values()} == {"not found"}


# Nothing stays behind


@pytest.mark.parametrize("data", [pdf(), b"%PDF-1.7 broken", b""])
def test_no_file_is_written(data, tmp_path, monkeypatch):
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    before = set(os.listdir("."))
    client.post("/plan", content=data)
    assert not list(tmp_path.iterdir())
    assert set(os.listdir(".")) == before


def test_a_value_that_is_repeated_too_often_still_gives_a_small_reply(monkeypatch):
    monkeypatch.setattr(upload, "MAX_PICTURES", 1)
    pictures = [p for found in read_upload(pdf()).pictures.values() for p in found]
    assert len(pictures) == 4
    assert sum(p is not None for p in pictures) == 1


def test_the_files_for_the_manual_test_do_what_its_page_says():
    files = make_test_pdfs.files()
    height = read_upload(files["3-wrong-height.pdf"]).prediction.fields["height_ft"]
    assert (height.reading.value, height.status) == (17, "found")
    assert height.snippets == ["Top of the little house | 17 ft"]
    unsure = read_upload(files["12-next-door-only.pdf"]).prediction.fields["height_ft"]
    assert (unsure.reading.value, unsure.status) == (None, "ambiguous")
    assert [mention.value for mention in unsure.reading.mentions] == [30]
    other = read_upload(files["4-other-words.pdf"]).prediction.fields.values()
    assert {field.status for field in other} == {"not found"}
    two = read_upload(files["2-two-values.pdf"]).prediction.fields["rear_setback_ft"]
    assert two.status == "ambiguous" and [m.value for m in two.reading.mentions] == [5, 7]
    clear = read_upload(files["1-clear.pdf"]).prediction.fields
    assert len(clear) == 16 and all(field.status == "found" for field in clear.values())


# Letters that come out as codes, together with pages that can be read


with_codes = make_test_pdfs.letters_without_names
GOOD = [("Lot size", "5,000 SF"), ("Rear yard", "7 ft"), ("Building height", "18 ft")]


@pytest.mark.parametrize(
    "pages", [[([], 40)], [([("A1.0", "")], 40)], [([], 40), ([("2", "")], 60)]]
)
def test_a_pdf_without_any_readable_page_is_refused(pages):
    assert refused(with_codes(*pages)) == "no_text"


def test_one_page_of_codes_does_not_hide_the_page_that_can_be_read():
    # There are more codes than letters, but only on the second page.
    body = client.post("/plan", content=with_codes((GOOD, 0), ([], 400))).json()
    assert body["pages"] == ["read", "no_text"]
    assert body["prediction"]["fields"]["lot_sqft"]["reading"]["value"] == 5000


@pytest.mark.parametrize(("codes", "state"), [(10, "read"), (20, "some_letters")])
def test_words_with_some_letters_missing_are_never_called_read(codes, state):
    body = client.post("/plan", content=with_codes((GOOD, codes))).json()
    assert body["pages"] == [state]
    assert body["prediction"]["fields"]["height_ft"]["reading"]["value"] == 18


def test_a_sideways_page_beside_a_scan_is_read_and_the_scan_is_named():
    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(drawn([TYPED], [SCAN]))))
    writer.pages[0].rotate(90)
    file = io.BytesIO()
    writer.write(file)
    assert client.post("/plan", content=file.getvalue()).json()["pages"] == ["read", "no_text"]
