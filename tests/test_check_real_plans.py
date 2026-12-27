"""Use a made-up PDF in place of a real plan. No real plan is ever needed for a test."""

import asyncio
from datetime import date

import pytest
import yaml

from scripts import check_real_plans, make_test_pdfs
from zonara.plan_schema import FIELDS

PLAN = make_test_pdfs.files()["1-clear.pdf"]


@pytest.fixture
def folder(tmp_path, monkeypatch):
    folder = tmp_path / "private" / "real-plans"
    folder.mkdir(parents=True)
    monkeypatch.setattr(check_real_plans, "FOLDER", folder)
    monkeypatch.setattr(check_real_plans, "ROOT", tmp_path)
    return folder


def write(folder, values: dict, by_me_on=date(2026, 12, 28), saved="private/real-plans/a.pdf"):
    record = yaml.safe_load((check_real_plans.Path("docs/real-plan-record.yaml")).read_text())
    record["plan"]["document_id"] = "Submission 000"
    record["file"]["saved_as"] = saved
    record["checked"]["by_me_on"] = by_me_on
    for name, value in values.items():
        record["fields"][name] = {"value": value, "as_written": "x", "page": 1, "sure": True}
    (folder / "a.yaml").write_text(yaml.safe_dump(record))
    (folder / "a.pdf").write_bytes(PLAN)
    return asyncio.run(check_real_plans.report(folder))


def row(report: str, name: str) -> str:
    [line] = [x for x in report.splitlines() if x.startswith(f"| {FIELDS[name].meaning} |")]
    return line.split("|")[2].strip()


def test_only_checked_values_are_right_or_wrong(folder):
    values = {"height_ft": 18.5, "lot_sqft": "5,100", "rear_on_alley": "no", "bedrooms": None}
    text = write(folder, values)
    assert row(text, "height_ft") == "right"
    assert row(text, "lot_sqft") == "wrong"
    assert row(text, "rear_on_alley") == "right"
    assert row(text, "bedrooms") == "false value"
    assert row(text, "covered_sqft") == "found, but not checked by you"
    assert "Fields that you checked: 4" in text and "Right among those: 2" in text


def test_nothing_is_right_before_a_person_checked_it(folder):
    text = write(folder, {"height_ft": 18.5}, by_me_on=None)
    assert row(text, "height_ft") == "found, but not checked by you"
    assert "Fields that you checked: 0" in text


def test_the_report_has_no_values_words_or_paths(folder):
    text = write(folder, {"height_ft": 18.5, "lot_sqft": 4000})
    for private in ("18.5", "18'", "5,000", "5000", "4000", str(folder)):
        assert private not in text


@pytest.mark.parametrize("saved", ["../a.pdf", "docs/a.pdf", "private/real-plans/none.pdf"])
def test_only_files_in_the_private_folder_are_read(folder, saved):
    assert "Not read" in write(folder, {}, saved=saved)
