"""Run the real checks on the worked examples and on incomplete or special projects."""

import copy
from datetime import date
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from zonara.checks import CHECKS, check_project, load_rulebook
from zonara.models import Project, Status

ROOT = Path(__file__).parent.parent
RULEBOOK = load_rulebook()
EXAMPLES = yaml.safe_load((ROOT / "rules" / "examples.yaml").read_text(encoding="utf-8"))
CASES = [
    pytest.param(rule, e, id=f"{rule}: {e['working']}")
    for rule, group in EXAMPLES.items()
    for e in group
]

GOOD = dict(
    special_cases=[], lot_sqft=6000, main_homes=1, adus=1, bedrooms=2, cottage_sqft=900,
    total_floor_sqft=3000, covered_sqft=2500, height_ft=24, roof_rise_per_12=4,
    front_setback_ft=60, side_setback_average_ft=6, side_setback_narrowest_ft=5,
    rear_setback_ft=6, rear_on_alley=False, building_gap_ft=10,
)


def report(rulebook=RULEBOOK, **changes):
    return check_project(Project(**(GOOD | changes)), rulebook)


def status(rule_id, rulebook=RULEBOOK, **changes):
    results = report(rulebook, **changes).results
    return next(r.status for r in results if r.rule_id == rule_id)


@pytest.mark.parametrize("rule_id, example", CASES)
def test_worked_example(rule_id, example):
    expected = Status.PASS if example["expected"] == "pass" else Status.PROBLEM
    assert status(rule_id, **example["facts"]) == expected


def test_good_project_passes():
    result = report()
    assert result.status == Status.PASS
    assert len(result.results) == 10


@pytest.mark.parametrize(
    "rule_id, fact", [(rule_id, f) for rule_id, (_, facts) in CHECKS.items() for f in facts]
)
def test_missing_fact_is_reported_not_guessed(rule_id, fact):
    assert status(rule_id, **{fact: None}) == Status.MISSING


def test_a_problem_outranks_missing_facts():
    result = report(covered_sqft=5000, height_ft=None)
    assert result.status == Status.PROBLEM
    assert result.message == "1 of 10 checks found a problem."


@pytest.mark.parametrize("case", RULEBOOK["needs_a_person"])
def test_special_case_goes_to_a_person_before_any_check(case):
    result = report(special_cases=[case], covered_sqft=5000)
    assert result.status == Status.REVIEW
    assert result.results == []


def test_unanswered_special_cases_are_missing():
    assert report(special_cases=None).status == Status.MISSING


def test_unknown_special_case_is_an_error():
    with pytest.raises(ValueError, match="Unknown special case"):
        report(special_cases=["shorline lot"])


@pytest.mark.parametrize(
    "day, expected", [(date(2026, 1, 20), Status.REVIEW), (date(2026, 1, 21), Status.PASS)]
)
def test_rules_apply_only_from_their_start_date(day, expected):
    assert report(application_date=day).status == expected


@pytest.mark.parametrize(
    "bad",
    [
        {"lot_sqft": 0},
        {"height_ft": -1},
        {"lot_size": 5000},
        {"side_setback_average_ft": 4, "side_setback_narrowest_ft": 5},
    ],
)
def test_impossible_or_misspelled_facts_are_rejected(bad):
    with pytest.raises(ValidationError):
        Project(**(GOOD | bad))


def test_changing_the_rule_file_changes_the_result():
    changed = copy.deepcopy(RULEBOOK)
    rule = next(r for r in changed["rules"] if r["id"] == "lot_coverage")
    rule["limits"]["max_percent"] = 40
    assert status("lot_coverage") == Status.PASS
    assert status("lot_coverage", changed) == Status.PROBLEM


def test_every_result_shows_its_rule_and_whether_it_is_confirmed():
    for result in report().results:
        rule = next(r for r in RULEBOOK["rules"] if r["id"] == result.rule_id)
        assert result.section == rule["section"]
        assert result.source_url.startswith("https://")
        assert result.rule_confirmed is rule["checked_against_code"]


@pytest.mark.parametrize(
    "facts, fix",
    [
        ({"covered_sqft": 3120}, "Cover 120 sq ft less of the lot."),
        ({"cottage_sqft": 1080}, "Make the cottage 80 sq ft smaller."),
        ({"adus": 3}, "Plan 1 fewer ADU."),
        ({"main_homes": 4, "adus": 2}, "Plan 2 fewer homes on this lot."),
        ({"total_floor_sqft": 4850}, "Remove 50 sq ft of floor area."),
        ({"height_ft": 38.5}, "Lower the cottage by 1.5 ft."),
        (
            {"height_ft": 34, "roof_rise_per_12": 2},
            "Lower the cottage by 2 ft, or use a roof pitch of at least 4:12.",
        ),
        ({"height_ft": 40, "roof_rise_per_12": 0}, "Lower the cottage by 8 ft."),
        ({"front_setback_ft": 12}, "Move the cottage 3 ft farther from the street."),
        ({"rear_setback_ft": 4}, "Move the cottage 1 ft away from the rear lot line."),
        ({"building_gap_ft": 4.5}, "Move the cottage 0.5 ft farther from the house."),
        (
            {"side_setback_average_ft": 4, "side_setback_narrowest_ft": 2},
            "Add 1 ft to the average side setback and add 1 ft at the narrowest point.",
        ),
        ({"side_setback_narrowest_ft": 2.5}, "Add 0.5 ft at the narrowest point."),
    ],
)
def test_fix_says_how_much_to_change(facts, fix):
    assert fix in [r.fix for r in report(**facts).results]


def test_only_problems_have_a_fix():
    for result in report(covered_sqft=5000, height_ft=None).results:
        assert (result.fix is not None) == (result.status == Status.PROBLEM)
