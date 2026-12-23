"""Check everything around PDF reading with stand-in readers. No AI is called."""

from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient
from reportlab.pdfgen.canvas import Canvas

from zonara.api import app
from zonara.models import Project
from zonara.reading import (
    FACTS,
    LONGEST_SIDE,
    MAX_BYTES,
    MAX_PAGES,
    FactFound,
    Reading,
    UnreadablePdf,
    clean,
    pdf_to_images,
)
from zonara.scoring import score_reading

PRACTICE = Path(__file__).parent.parent / "testset" / "practice"
APPLICATIONS = yaml.safe_load((PRACTICE / "applications.yaml").read_text(encoding="utf-8"))
CASES = ["protected tree", "shoreline lot"]


def perfect_reading(facts):
    return Reading(
        facts=[
            FactFound(fact=fact, value=str(value), page=1)
            for fact, value in facts.items()
            if fact != "special_cases"
        ],
        special_cases=facts.get("special_cases"),
    )


def blank_pdf(tmp_path, pages=1, size=(200, 200)):
    path = tmp_path / "blank.pdf"
    canvas = Canvas(str(path), pagesize=size)
    for _ in range(pages):
        canvas.showPage()
    canvas.save()
    return path.read_bytes()


@pytest.fixture
def client():
    yield TestClient(app)
    app.state.reader = None


def png_size(png):
    assert png.startswith(b"\x89PNG")
    return int.from_bytes(png[16:20]), int.from_bytes(png[20:24])


def test_each_page_becomes_an_image():
    images = pdf_to_images((PRACTICE / "pdfs" / "P02.pdf").read_bytes())
    assert [png_size(image)[0] for image in images] == [1275] * 3  # 8.5 inches at 150 dpi


def test_large_sheets_are_scaled_down(tmp_path):
    [image] = pdf_to_images(blank_pdf(tmp_path, size=(36 * 72, 24 * 72)))
    assert max(png_size(image)) == LONGEST_SIDE


@pytest.mark.parametrize("data", [b"", b"not a pdf", b"0" * (MAX_BYTES + 1)])
def test_files_that_cannot_be_read(data):
    with pytest.raises(UnreadablePdf):
        pdf_to_images(data)


def test_too_many_pages(tmp_path):
    with pytest.raises(UnreadablePdf, match="pages"):
        pdf_to_images(blank_pdf(tmp_path, pages=MAX_PAGES + 1))


def test_clean_keeps_agreeing_values_and_flags_conflicts():
    found = [("height_ft", "24", 1), ("height_ft", "24.0", 2), ("lot_sqft", "5,000", 1)]
    found += [("bedrooms", "2", 1), ("bedrooms", "3", 2), ("adus", "1", 9), ("main_homes", " ", 1)]
    reading = Reading(facts=[FactFound(fact=f, value=v, page=p) for f, v, p in found])
    result = clean(reading, page_count=2, known_cases=CASES)
    assert {fact: item.value for fact, item in result.facts.items()} == {
        "height_ft": "24",
        "lot_sqft": "5000",
    }
    assert result.conflicting == ["bedrooms"]


@pytest.mark.parametrize(
    "read, expected",
    [
        (None, None),
        ([], []),
        (["protected tree", "volcano"], ["protected tree"]),
        (["volcano"], None),
    ],
)
def test_unknown_special_cases_never_become_none_apply(read, expected):
    assert clean(Reading(special_cases=read), 1, CASES).special_cases == expected


@pytest.mark.parametrize("app_id", APPLICATIONS)
def test_a_perfect_reading_scores_full_marks(app_id):
    facts = APPLICATIONS[app_id]["facts"]
    reading = clean(perfect_reading(facts), 1, facts.get("special_cases") or [])
    score = score_reading(reading, facts)
    assert score.share_correct == 1
    assert not score.wrong + score.missed + score.invented


def test_each_kind_of_reading_mistake_is_counted():
    facts = APPLICATIONS["P15"]["facts"]  # the height is missing from this PDF
    reading = perfect_reading({**facts, "height_ft": 24, "lot_sqft": 9, "adus": "one"})
    reading.facts = [item for item in reading.facts if item.fact != "bedrooms"]
    score = score_reading(clean(reading, 1, CASES), facts)
    assert score.invented == ["height_ft"]
    assert sorted(score.wrong) == ["adus", "lot_sqft"]
    assert score.missed == ["bedrooms"]
    assert score.share_correct == pytest.approx(1 - 3 / len(facts))


def test_reader_can_return_every_fact():
    assert {*FACTS, "special_cases"} == set(Project.model_fields)


def test_reading_is_off_until_a_reader_is_set(client):
    assert client.get("/features").json() == {"pdf_reading": False}
    assert client.post("/read", content=b"x").status_code == 503


def test_read_returns_values_with_their_pages(client):
    app.state.reader = lambda images: Reading(
        facts=[FactFound(fact="height_ft", value="24", page=len(images))], special_cases=[]
    )
    assert client.get("/features").json() == {"pdf_reading": True}
    pdf = (PRACTICE / "pdfs" / "P01.pdf").read_bytes()
    assert client.post("/read", content=pdf).json() == {
        "facts": {"height_ft": {"fact": "height_ft", "value": "24", "page": 2}},
        "conflicting": [],
        "special_cases": [],
    }
    assert client.post("/read", content=b"0" * (MAX_BYTES + 1)).status_code == 422
