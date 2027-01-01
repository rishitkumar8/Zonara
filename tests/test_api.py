"""Check the web API, and that the web form asks for the same facts as the checks."""

import json
import tomllib
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from zonara.api import RULEBOOK, app
from zonara.models import Project

ROOT = Path(__file__).parent.parent
WEB = ROOT / "web" / "app"
SAMPLE = json.loads((ROOT / "samples" / "cottage.json").read_text(encoding="utf-8"))
client = TestClient(app)


def read_web(name):
    return json.loads((WEB / name).read_text(encoding="utf-8"))


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_check_returns_the_report():
    response = client.post("/check", json=SAMPLE)
    report = response.json()
    assert response.status_code == 200
    assert report["status"] == "problem found"
    assert report["rules_saved_on"] == str(RULEBOOK["frozen_on"])
    problems = {r["rule_id"] for r in report["results"] if r["status"] == "problem found"}
    assert problems == {"lot_coverage", "rear_setback"}


def test_numbers_may_arrive_as_text():
    as_text = {k: str(v) if type(v) in (int, float) else v for k, v in SAMPLE.items()}
    assert client.post("/check", json=as_text).json() == client.post("/check", json=SAMPLE).json()


def test_missing_facts_are_named():
    results = client.post("/check", json=SAMPLE | {"height_ft": None}).json()["results"]
    assert next(r for r in results if r["rule_id"] == "height")["missing_facts"] == ["height_ft"]


@pytest.mark.parametrize(
    "bad",
    [
        {"lot_sqft": "big"},
        {"lot_sqft": "1e999999"},
        {"height_ft": "0e-999999"},
        {"height_ft": "NaN"},
        {"adus": 1.5},
        {"adus": 10**30},
        {"special_cases": ["volcano"]},
        {"unknown": 1},
    ],
)
def test_bad_facts_are_refused(bad):
    assert client.post("/check", json=SAMPLE | bad).status_code == 422


def test_web_form_asks_for_every_fact():
    asked = {field["key"] for group in read_web("fields.json") for field in group["fields"]}
    assert asked | {"special_cases", "application_date"} == set(Project.model_fields)


def test_web_form_lists_every_special_case():
    assert set(read_web("special-cases.json")) == set(RULEBOOK["needs_a_person"])


def test_web_says_how_far_the_rules_were_checked():
    shown = read_web("rules-checked.json")
    assert f"Ordinance {shown['ordinance']} " in RULEBOOK["sources"]["ordinance"]["title"]
    assert shown["searchedUntil"] == str(RULEBOOK["later_ordinances"]["last_passed_on"])


def test_web_example_is_the_sample_project():
    assert read_web("example.json") == SAMPLE


def test_saved_report_for_the_planner_is_up_to_date():
    # The web tests check that sample-project.json matches the drawing on the home page.
    project = json.loads((ROOT / "web" / "tests" / "sample-project.json").read_text("utf-8"))
    assert client.post("/check", json=project).json() == read_web("planner/sample-report.json")


def test_both_hosts_install_the_same_packages():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))
    required = (ROOT / "requirements-api.txt").read_text("utf-8").split()
    assert project["project"]["dependencies"] == required
