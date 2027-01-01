"""Check the 62 made-up applications, their known answers and their PDFs."""

import copy
import hashlib
import sys
from collections import Counter
from pathlib import Path

import pytest
from pypdf import PdfReader

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from check_answers import SETS, TESTSET, differences, load  # noqa: E402
from make_pdfs import FACTS, SPECIAL_CASES, make_pdf, show  # noqa: E402

from zonara.checks import CHECKS, check_project, load_rulebook  # noqa: E402
from zonara.models import Project, Status  # noqa: E402

RULEBOOK = load_rulebook()
APPLICATIONS = {name: load(name, "applications.yaml") for name in SETS}
ANSWERS = {name: load(name, "answers.yaml") for name in SETS}
ALL = [pytest.param(name, app_id, id=app_id) for name in SETS for app_id in APPLICATIONS[name]]


def with_limit(rule_id, **limits):
    changed = copy.deepcopy(RULEBOOK)
    next(r for r in changed["rules"] if r["id"] == rule_id)["limits"].update(limits)
    return changed


def mismatches(rulebook):
    return {
        app_id
        for name in SETS
        for app_id, application in APPLICATIONS[name].items()
        if differences(application["facts"], ANSWERS[name][app_id], rulebook)
    }


@pytest.mark.parametrize("name, app_id", ALL)
def test_known_answer_matches_the_checks(name, app_id):
    assert differences(APPLICATIONS[name][app_id]["facts"], ANSWERS[name][app_id], RULEBOOK) == []


def test_set_sizes_and_ids():
    assert len(APPLICATIONS["practice"]) >= 20
    assert len(APPLICATIONS["locked"]) == 40
    for name in SETS:
        assert set(APPLICATIONS[name]) == set(ANSWERS[name])


@pytest.mark.parametrize("name", SETS)
def test_every_rule_is_broken_at_least_once(name):
    broken = Counter(rule for a in ANSWERS[name].values() for rule in a.get("problems", {}))
    assert set(broken) == set(CHECKS)


def test_every_special_case_appears():
    used = {
        case
        for name in SETS
        for a in APPLICATIONS[name].values()
        for case in a["facts"].get("special_cases", [])
    }
    assert used == set(RULEBOOK["needs_a_person"]) == set(SPECIAL_CASES)


@pytest.mark.parametrize("app_id", ["P21", "P22"])
def test_these_lots_would_pass_if_nobody_named_the_special_case(app_id):
    """Why the two cases exist: every check passes, but the front setback may be measured wrongly."""
    facts = APPLICATIONS["practice"][app_id]["facts"]
    assert check_project(Project(**facts), RULEBOOK).status == Status.REVIEW
    assert check_project(Project(**facts | {"special_cases": []}), RULEBOOK).status == Status.PASS


@pytest.mark.parametrize("name, app_id", ALL)
def test_numbers_fit_the_drawing(name, app_id):
    facts, site = APPLICATIONS[name][app_id]["facts"], APPLICATIONS[name][app_id]["site"]
    lot_w, lot_d = site["lot"]
    _, house_y, house_w, house_d = site["house"]
    side, y, w, d = site["cottage"]
    front_side = site.get("front_half_side_setback", side)
    cottage_area = w * d - (front_side - side) * d / 2
    gap = house_y - y - d if y < house_y else y - house_y - house_d
    drawn = {
        "lot_sqft": lot_w * lot_d,
        "front_setback_ft": y,
        "rear_setback_ft": lot_d - y - d,
        "side_setback_narrowest_ft": side,
        "side_setback_average_ft": (side + front_side) / 2,
        "building_gap_ft": gap,
    }
    for fact, value in drawn.items():
        assert facts.get(fact, value) == value, fact
    assert facts.get("covered_sqft", 10**9) >= house_w * house_d + cottage_area


@pytest.mark.parametrize("name, app_id", ALL)
def test_pdf_shows_known_facts_and_leaves_out_missing_ones(name, app_id):
    application = APPLICATIONS[name][app_id]
    facts = application["facts"]
    pages = PdfReader(TESTSET / name / "pdfs" / f"{app_id}.pdf").pages
    text = " ".join(" ".join(page.extract_text() for page in pages).split())
    on_drawing = {
        "height_ft": "Height {} ft",
        "roof_rise_per_12": "Roof pitch {}",
        "front_setback_ft": "Front {} ft",
        "side_setback_narrowest_ft": "Side {} ft at narrowest",
        "side_setback_average_ft": "{} ft on average",
        "rear_setback_ft": "Rear {} ft",
        "building_gap_ft": "Gap {} ft",
    }
    for fact, (label, sentence) in FACTS.items():
        unit = " sq ft" if fact.endswith("_sqft") else " ft" if fact.endswith("_ft") else ""
        forms = [f"{label} {{}}{unit}", sentence, on_drawing.get(fact, sentence)]
        if fact == "rear_on_alley":
            shown = ("no alley" in text) or ("Alley" in text)
        elif fact in facts:
            shown = any(form.format(show(fact, facts[fact])) in text for form in forms)
        else:
            shown = any(form.split("{}")[0] in text for form in forms if form.split("{}")[0])
        assert shown == (fact in facts), fact
    assert ("special site conditions" in text) == (facts.get("special_cases") == [])
    for case in facts.get("special_cases", []):
        assert SPECIAL_CASES[case] in text


def test_same_data_makes_the_same_pdf(tmp_path):
    for file in ("a.pdf", "b.pdf"):
        make_pdf("P02", APPLICATIONS["practice"]["P02"], tmp_path / file)
    assert (tmp_path / "a.pdf").read_bytes() == (tmp_path / "b.pdf").read_bytes()


def test_locked_files_have_not_changed():
    folder = TESTSET / "locked"
    lines = (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    recorded = {file: digest for digest, file in (line.split() for line in lines)}
    assert set(recorded) == {"applications.yaml"} | {
        f"pdfs/{path.name}" for path in (folder / "pdfs").iterdir()
    }
    for file, digest in recorded.items():
        assert hashlib.sha256((folder / file).read_bytes()).hexdigest() == digest, file


def test_changing_a_limit_lists_only_the_answers_to_update():
    # L12 (1,240 sq ft) and L27 (1,205) now meet the limit. P17 (1,250) is still over it,
    # but its working shows the old limit.
    changed = with_limit("cottage_size", max_sqft_3_or_more_bedrooms=1249)
    assert mismatches(changed) == {"P17", "L12", "L27"}
