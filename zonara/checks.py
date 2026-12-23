"""The ten zoning checks.

No AI is used here: the same facts always give the same report. Limits come from
the rule file, so changing a number there changes the check.
"""

from decimal import Decimal
from pathlib import Path
from typing import NamedTuple

import yaml

from .models import Project, Report, Result, Status

DEFAULT_RULES = Path(__file__).parent.parent / "rules" / "seattle_2026.yaml"


def load_rulebook(path: str | Path = DEFAULT_RULES) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


class Outcome(NamedTuple):
    passed: bool
    message: str
    actual: Decimal | int
    limit: Decimal | int
    fix: str  # only used when the check does not pass


# In each check, `n` holds the rule's limits.


def lot_coverage(p: Project, n: dict) -> Outcome:
    limit = p.lot_sqft * _dec(n["max_percent"]) / 100
    return Outcome(
        p.covered_sqft <= limit,
        f"Buildings cover {_num(p.covered_sqft)} sq ft. "
        f"The limit is {_num(limit)} sq ft ({n['max_percent']}% of {_num(p.lot_sqft)}).",
        p.covered_sqft,
        limit,
        f"Cover {_num(p.covered_sqft - limit)} sq ft less of the lot.",
    )


def cottage_size(p: Project, n: dict) -> Outcome:
    large = p.bedrooms >= 3
    limit = n["max_sqft_3_or_more_bedrooms"] if large else n["max_sqft_up_to_2_bedrooms"]
    return Outcome(
        p.cottage_sqft <= limit,
        f"The cottage is {_num(p.cottage_sqft)} sq ft. "
        f"The limit is {_num(limit)} sq ft with {_count(p.bedrooms, 'bedroom')}.",
        p.cottage_sqft,
        limit,
        f"Make the cottage {_num(p.cottage_sqft - limit)} sq ft smaller.",
    )


def adu_count(p: Project, n: dict) -> Outcome:
    limit = n["max_adus"]
    return Outcome(
        p.adus <= limit,
        f"The lot has {_count(p.adus, 'ADU')}, counting the new cottage. The limit is {limit}.",
        p.adus,
        limit,
        f"Plan {_count(p.adus - limit, 'fewer ADU')}.",
    )


def density(p: Project, n: dict) -> Outcome:
    exact = p.lot_sqft / _dec(n["sqft_per_unit"])
    limit = int(exact)
    if exact - limit > _dec(n["round_up_above"]):
        limit += 1
    if p.lot_sqft < n["small_lot_under_sqft"]:
        limit = max(limit, n["small_lot_max_units"])
    return Outcome(
        p.units <= limit,
        f"There are {p.units} homes, counting ADUs. This lot allows {limit}.",
        p.units,
        limit,
        f"Plan {_count(p.units - limit, 'fewer home')} on this lot.",
    )


def floor_area_ratio(p: Project, n: dict) -> Outcome:
    lot_per_unit = p.lot_sqft / p.units
    far = next(
        _dec(row["far"]) for row in n["table"] if lot_per_unit > row["lot_sqft_per_unit_above"]
    )
    limit = p.lot_sqft * far
    why = f"{_num(p.lot_sqft)} x {far}"
    if p.lot_sqft < n["small_lot_under_sqft"] and limit < n["small_lot_min_allowance_sqft"]:
        limit = _dec(n["small_lot_min_allowance_sqft"])
        why = "small-lot allowance"
    return Outcome(
        p.total_floor_sqft <= limit,
        f"Total floor area is {_num(p.total_floor_sqft)} sq ft. "
        f"The limit is {_num(limit)} sq ft ({why}).",
        p.total_floor_sqft,
        limit,
        f"Remove {_num(p.total_floor_sqft - limit)} sq ft of floor area.",
    )


def height(p: Project, n: dict) -> Outcome:
    flat_limit = _dec(n["max_ft"])
    pitched_limit = flat_limit + _dec(n["pitched_roof_extra_ft"])
    pitched = p.roof_rise_per_12 >= n["min_pitch_rise_per_12"]
    limit = pitched_limit if pitched else flat_limit
    roof = (
        f"including {n['pitched_roof_extra_ft']} ft for the pitched roof"
        if pitched
        else "without extra roof height"
    )
    fix = f"Lower the cottage by {_num(p.height_ft - limit)} ft"
    if not pitched and p.height_ft <= pitched_limit:
        fix += f", or use a roof pitch of at least {n['min_pitch_rise_per_12']}:12"
    return Outcome(
        p.height_ft <= limit,
        f"The cottage is {_num(p.height_ft)} ft tall. The limit is {_num(limit)} ft, {roof}.",
        p.height_ft,
        limit,
        fix + ".",
    )


def front_setback(p: Project, n: dict) -> Outcome:
    limit = n["min_ft_3_or_more_units"] if p.units >= 3 else n["min_ft_1_or_2_units"]
    return Outcome(
        p.front_setback_ft >= limit,
        f"The front setback is {_num(p.front_setback_ft)} ft. "
        f"At least {limit} ft is needed with {p.units} homes.",
        p.front_setback_ft,
        limit,
        f"Move the cottage {_num(limit - p.front_setback_ft)} ft farther from the street.",
    )


def side_setback(p: Project, n: dict) -> Outcome:
    average, narrowest = p.side_setback_average_ft, p.side_setback_narrowest_ft
    average_limit, narrowest_limit = n["min_average_ft"], n["min_ft"]
    fixes = []
    if average < average_limit:
        fixes.append(f"add {_num(average_limit - average)} ft to the average side setback")
    if narrowest < narrowest_limit:
        fixes.append(f"add {_num(narrowest_limit - narrowest)} ft at the narrowest point")
    # Report the average, unless only the narrowest point is too small.
    only_narrowest = average >= average_limit and narrowest < narrowest_limit
    return Outcome(
        not fixes,
        f"The side setback averages {_num(average)} ft and is {_num(narrowest)} ft at its "
        f"narrowest. It needs {average_limit} ft on average and {narrowest_limit} ft everywhere.",
        narrowest if only_narrowest else average,
        narrowest_limit if only_narrowest else average_limit,
        " and ".join(fixes).capitalize() + ".",
    )


def rear_setback(p: Project, n: dict) -> Outcome:
    limit = n["min_ft_on_alley"] if p.rear_on_alley else n["min_ft"]
    place = "on an alley" if p.rear_on_alley else "without an alley"
    return Outcome(
        p.rear_setback_ft >= limit,
        f"The rear setback is {_num(p.rear_setback_ft)} ft. "
        f"At least {limit} ft is needed {place}.",
        p.rear_setback_ft,
        limit,
        f"Move the cottage {_num(limit - p.rear_setback_ft)} ft away from the rear lot line.",
    )


def building_gap(p: Project, n: dict) -> Outcome:
    limit = n["min_ft"]
    return Outcome(
        p.building_gap_ft >= limit,
        f"The gap between buildings is {_num(p.building_gap_ft)} ft. "
        f"At least {limit} ft is needed.",
        p.building_gap_ft,
        limit,
        f"Move the cottage {_num(limit - p.building_gap_ft)} ft farther from the house.",
    )


# Rule id in the rule file -> (check, facts it needs)
CHECKS = {
    "lot_coverage": (lot_coverage, ["lot_sqft", "covered_sqft"]),
    "cottage_size": (cottage_size, ["cottage_sqft", "bedrooms"]),
    "adu_count": (adu_count, ["adus"]),
    "density": (density, ["lot_sqft", "main_homes", "adus"]),
    "floor_area_ratio": (
        floor_area_ratio,
        ["lot_sqft", "main_homes", "adus", "total_floor_sqft"],
    ),
    "height": (height, ["height_ft", "roof_rise_per_12"]),
    "front_setback": (front_setback, ["front_setback_ft", "main_homes", "adus"]),
    "side_setback": (side_setback, ["side_setback_average_ft", "side_setback_narrowest_ft"]),
    "rear_setback": (rear_setback, ["rear_setback_ft", "rear_on_alley"]),
    "building_gap": (building_gap, ["building_gap_ft"]),
}


def check_project(project: Project, rulebook: dict) -> Report:
    """Check the scope first, then run every rule."""
    if project.special_cases is None:
        return Report(
            status=Status.MISSING,
            message="Say which special cases apply, or confirm that none do.",
        )
    unknown = set(project.special_cases) - set(rulebook["needs_a_person"])
    if unknown:
        raise ValueError(f"Unknown special case: {', '.join(sorted(unknown))}")
    if project.special_cases:
        return Report(
            status=Status.REVIEW,
            message="A person must review this project: " + ", ".join(project.special_cases) + ".",
        )
    if project.application_date and project.application_date < rulebook["effective_from"]:
        return Report(
            status=Status.REVIEW,
            message=f"These rules only apply from {rulebook['effective_from']}.",
        )

    results = [_run(rule, project, rulebook["sources"]) for rule in rulebook["rules"]]
    found = {r.status for r in results}
    if Status.PROBLEM in found:
        problems = sum(r.status == Status.PROBLEM for r in results)
        return Report(
            status=Status.PROBLEM,
            message=f"{problems} of {len(results)} checks found a problem.",
            results=results,
        )
    if Status.MISSING in found:
        return Report(
            status=Status.MISSING,
            message="No problem found so far, but some facts are missing.",
            results=results,
        )
    return Report(
        status=Status.PASS, message=f"All {len(results)} checks passed.", results=results
    )


def _run(rule: dict, project: Project, sources: dict) -> Result:
    check, needed = CHECKS[rule["id"]]
    about_the_rule = {
        "rule_id": rule["id"],
        "name": rule["name"],
        "section": rule["section"],
        "quote": rule["quote"],
        "source_url": f"{sources[rule['source']]['url']}#page={rule['page']}",
        "rule_confirmed": rule["checked_against_code"],
    }
    missing = [fact for fact in needed if getattr(project, fact) is None]
    if missing:
        return Result(
            status=Status.MISSING,
            message="Add: " + ", ".join(fact.replace("_", " ") for fact in missing) + ".",
            missing_facts=missing,
            **about_the_rule,
        )
    outcome = check(project, rule["limits"])
    return Result(
        status=Status.PASS if outcome.passed else Status.PROBLEM,
        message=outcome.message,
        actual=outcome.actual,
        limit=outcome.limit,
        fix=None if outcome.passed else outcome.fix,
        **about_the_rule,
    )


def _dec(value: int | float) -> Decimal:
    return Decimal(str(value))


def _num(value: Decimal | int) -> str:
    """Show 3000 as 3,000 and 4.90 as 4.9."""
    text = f"{value:,f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def _count(number: int, noun: str) -> str:
    return f"{number} {noun}" if number == 1 else f"{number} {noun}s"
