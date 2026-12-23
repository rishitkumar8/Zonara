"""Check the training data: every answer is where the data says, and nothing comes from the test set."""

import json
import sys
from pathlib import Path

import pypdfium2 as pdfium
import pytest
import yaml

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import make_pdfs  # noqa: E402
import make_training_pdfs as training  # noqa: E402

from zonara.models import Project  # noqa: E402

COUNT = 150


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    folder = tmp_path_factory.mktemp("training")
    training.make(COUNT, folder)
    lines = (folder / "answers.jsonl").read_text(encoding="utf-8").splitlines()
    return folder, [json.loads(line) for line in lines]


def squash(text):
    return "".join(text.split())


def test_each_answer_is_in_its_box_and_on_the_page(made):
    folder, rows = made
    for row in rows:
        pdf = pdfium.PdfDocument(folder / "pdfs" / f"{row['id']}.pdf")
        for answer in row["answers"]:
            page = pdf[answer["page"] - 1]
            left, bottom, right, top = answer["box"]
            width, height = page.get_size()
            assert 0 < left < right < width and 30 < bottom < top < height, (row["id"], answer)
            found = page.get_textpage().get_text_bounded(left - 1, bottom - 1, right + 1, top + 1)
            assert squash(answer["text"]) in squash(found), (row["id"], answer, found)
        pdf.close()


def test_every_fact_is_shown_once_and_makes_a_valid_project(made):
    for row in made[1]:
        Project(**row["facts"])
        shown = [a["fact"] for a in row["answers"] if not a["fact"].startswith("special_cases")]
        assert sorted(shown) == sorted(set(row["facts"]) - {"special_cases"})
        cases = {a["fact"][14:] for a in row["answers"] if a["fact"].startswith("special_cases")}
        expected = row["facts"].get("special_cases")
        assert cases == (set() if expected is None else set(expected) or {"none"})


def test_all_facts_cases_and_layouts_are_covered():
    names = set(Project.model_fields) - {"special_cases"}
    assert set(training.LABELS) == set(training.SENTENCES) == names
    assert set(training.CASES) == set(make_pdfs.SPECIAL_CASES)


def test_the_same_seed_gives_the_same_files(tmp_path):
    training.make(5, tmp_path / "a")
    training.make(5, tmp_path / "b")
    for file in (tmp_path / "a").rglob("*.*"):
        assert file.read_bytes() == (tmp_path / "b" / file.relative_to(tmp_path / "a")).read_bytes()


def test_no_wording_is_shared_with_the_test_set():
    ours = {text for texts in training.LABELS.values() for text in texts}
    ours |= {text for texts in training.SENTENCES.values() for text in texts}
    ours |= {text for texts in training.CASES.values() for text in texts} | set(training.NO_CASES)
    theirs = {text for pair in make_pdfs.FACTS.values() for text in pair}
    theirs |= set(make_pdfs.SPECIAL_CASES.values()) | {make_pdfs.NO_SPECIAL_CASES}
    assert not {text.lower() for text in ours} & {text.lower() for text in theirs}


def test_no_project_is_shared_with_the_test_set(made):
    def key(facts):
        return tuple(str(facts.get(name)) for name in ("lot_sqft", "cottage_sqft", "covered_sqft"))

    ours = {key(row["facts"]) for row in made[1] if row["facts"].get("cottage_sqft")}
    for name in ("practice", "locked"):
        text = (ROOT / "testset" / name / "applications.yaml").read_text(encoding="utf-8")
        assert not ours & {key(app["facts"]) for app in yaml.safe_load(text).values()}
