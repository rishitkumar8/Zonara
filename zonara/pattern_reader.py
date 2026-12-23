"""The simplest plan reader: fixed word patterns, with no training.

Our trained model has to beat this one. The patterns are common words from permit forms.
"""

import re

from .candidates import SENTENCE_END, find_candidates
from .pdf_text import Segment
from .reading import FactFound, Reading

# Fact, kind of value, and the words that must be near it. The first match wins.
PATTERNS = [
    ("application_date", "date", r"appl|submi|filed|^date"),
    ("lot_sqft", "area", r"\b(lot|property|parcel|site) (area|size)|\b(lot|property|parcel) (is|has|measures)"),
    ("covered_sqft", "area", r"cover|footprint"),
    ("total_floor_sqft", "area", r"total|all buildings|combined|whole (lot|site)"),
    ("cottage_sqft", "area", r"cottage|dadu|gross floor|living|gfa"),
    ("main_homes", "count", r"(main|principal|primary|existing) (home|house|dwelling|residence)"),
    ("adus", "count", r"\badus?\b|accessory"),
    ("bedrooms", "count", r"cottage.*bed|bed.*cottage|dadu.*bed|bed.*dadu|^bedrooms"),
    ("roof_rise_per_12", "pitch", r"roof|pitch|slope"),
    ("height_ft", "length", r"height|\btall\b|\bhigh\b"),
    ("building_gap_ft", "length", r"\bgap\b|between|separat"),
    ("side_setback_average_ft", "length", r"side.*(average|avg|mean)|(average|avg|mean).*side"),
    ("side_setback_narrowest_ft", "length", r"side.*(narrow|min|least|closest)|(narrow|min|least|closest).*side"),
    ("front_setback_ft", "length", r"\bfront\b"),
    ("rear_setback_ft", "length", r"\b(rear|back)\b"),
    ("rear_on_alley", "yes_no", r"alley"),
]  # fmt: skip
LIMIT = re.compile(r"\b(max|min|maximum|allowed|required|limit|code)\b\.?$|^(allowed|required)", re.I)

CASES = {
    "environmentally critical area": r"critical area|\beca\b|steep slope|wetland",
    "shoreline lot": r"shoreline",
    "protected tree": r"(protected|exceptional) tree|tree protection|tier \d",
    "conversion of an existing building": r"conver|existing (garage|shed|building) (into|to)",
    "through lot": r"through lot|streets? .*front and (rear|back)",
    "frequent-transit exception": r"transit",
    "stacked units": r"stacked|on top of",
    "shed or butterfly roof above 32 ft": r"(butterfly|shed) roof",
    "driveway or parking aisle between the buildings": r"(driveway|aisle).*(between|separates)",
    "claim for the 42 ft height limit": r"\b42[ -](ft|foot|feet)",
}
NONE_APPLY = re.compile(r"\bnone\b|\bno (critical|special)", re.I)


def read_with_patterns(segments: list[Segment]) -> Reading:
    facts = []
    for candidate in find_candidates(segments):
        fact = _which_fact(candidate)
        if fact:
            facts.append(FactFound(fact=fact, value=candidate.value, page=candidate.page))
    return Reading(facts=facts, special_cases=_special_cases(segments))


def _which_fact(candidate) -> str | None:
    if LIMIT.search(candidate.after) and candidate.label:
        return None  # such as "1,000 sq ft max", which is a limit and not the project
    # Read the words beside the value first, and the whole sentence only if they do not help.
    for words in (candidate.label, f"{candidate.before} {candidate.after}", candidate.sentence):
        for fact, kind, pattern in PATTERNS:
            if candidate.kind == kind and re.search(pattern, words, re.I):
                return fact
    return None


def _special_cases(segments: list[Segment]) -> list[str] | None:
    text = " ".join(segment.text for segment in segments)
    cases, none_apply = set(), False
    for sentence in SENTENCE_END.split(text):
        if NONE_APPLY.search(sentence):
            none_apply = True
            continue
        cases |= {case for case, words in CASES.items() if re.search(words, sentence, re.I)}
    if cases:
        return sorted(cases)
    return [] if none_apply else None
