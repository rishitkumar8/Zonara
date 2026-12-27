"""Upload made-up PDFs, and check the values, their places on the page, and every refusal."""

import base64
import io
import os
import tempfile
import time

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen.canvas import Canvas

from scripts import make_test_pdfs
from zonara import api, upload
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


def test_a_slow_pdf_is_refused_in_time(monkeypatch):
    monkeypatch.setattr(api, "READ_SECONDS", 0.1)
    monkeypatch.setattr(api, "read_upload", lambda data: time.sleep(0.5))
    assert refused(pdf()) == "too_slow"


def test_an_unknown_error_says_nothing_about_the_server(monkeypatch, caplog):
    def broken(data):
        raise RuntimeError("secret text from /home/someone/plan.pdf")

    monkeypatch.setattr(api, "read_upload", broken)
    assert refused(pdf()) == "failed"
    assert "secret" not in caplog.text and "RuntimeError" in caplog.text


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
    wrong = read_upload(files["3-wrong-height.pdf"]).prediction.fields["height_ft"]
    assert (wrong.reading.value, wrong.status) == (30, "found")
    two = read_upload(files["2-two-values.pdf"]).prediction.fields["rear_setback_ft"]
    assert two.status == "ambiguous" and [m.value for m in two.reading.mentions] == [5, 7]
    clear = read_upload(files["1-clear.pdf"]).prediction.fields
    assert len(clear) == 16 and all(field.status == "found" for field in clear.values())
