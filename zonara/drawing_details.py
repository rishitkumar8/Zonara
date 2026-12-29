"""Values on a drawing that are never an answer, such as the thickness of a slab.

A plan sheet has hundreds of measurements. Most describe a part of the building, a room, or what the
rules ask for. This leaves out the ones that say so. It does not decide whose height a value is:
the known mistakes with neighbors, demolished buildings and typical heights are still there.
docs/real-plan-reading.md
"""

import re

from .candidates import Candidate
from .plan_schema import FIELDS, Kind

HEIGHT = re.compile(
    r"height|\bhgt\b|\btall\b|\bhigh\b|\bridge\b|\bgrade\b|\btop of|above (?:the )?ground", re.I
)
# What the rules ask for. "Minimum" is not here, because it can also mean the narrowest place.
RULE = re.compile(r"\b(?:required|req'?d|req\.|allowable|limits?|bonus)(?!\w)", re.I)
# Parts of a building and heights inside a room. AFF is "above the finished floor" of a room, unless
# the label names the roof or the whole building.
PART = re.compile(
    r"\b(?:beams?|slabs?|footings?|studs?|framing|joists?|rafters?|trusses|walls?|plates?"
    r"|windows?|doors?|sills?|headers?|steps?|stairs?|risers?|railings?|guardrails?|counters?"
    r"|cabinets?|shelf|shelves|closets?|tank|heater|mounted|fixtures?"
    r"|clr|clear(?:ance)?|aff)\b|\ba\.f\.f",
    re.I,
)
WHOLE = re.compile(r"\b(?:overall|total|building|bldg|roof|ridge height|dadu|cottage)\b", re.I)
PLACE = re.compile(r"setback|\byard\b|\bside\b|\bline\b|boundary|\bfront\b|\brear\b", re.I)
# The end of a line in the middle of a sentence, and not a label. "Option A" is a label.
CUT_OFF = re.compile(r"\b(?:of|the|and|with|by|for|at|(?-i:a)|or|on|in|from)$", re.I)
A_NAME = re.compile(
    r"\b(?:level|lvl|floor|sheet|option|phase|type|unit|bed|bedroom|no\.?"
    r"|titles?|chapters?|sections?|tables?|codes?|notes?|details?) ?$",
    re.I,
)
# A sentence that tells the builder or the owner what to do, and does not describe this plan.
INSTRUCTION = re.compile(
    r"\b(?:shall|must|comply|considering)\b|\b(?:minimum|maximum|min\.?|max\.?) of\b", re.I
)
COMPARED = re.compile(r"[<>≤≥][ /=]*$")
OR_LESS = re.compile(r"^ ?or (?:less|more|greater|fewer|larger|smaller)\b", re.I)
# "Average grade" names the ground, and not the height of a building.
THE_GROUND = re.compile(
    r"(?:(?:avg\.?|average|mean|existing|finished|natural) )*grade(?: (?:level|plane|line))?", re.I
)
EXISTING = re.compile(r"^\(e\)", re.I)  # how drawings mark what is there today
CLEAR_SPACE = re.compile(r"\bclear (?:space|width|opening)|\bclearance\b", re.I)
A_GARAGE = re.compile(r"^ ?(?:level \d+ )?garage\b", re.I)


def is_a_detail(candidate: Candidate) -> bool:
    label, before, after = candidate.label, candidate.before, candidate.after
    words = label or f"{before} {after}"
    if CUT_OFF.search(label) or EXISTING.search(label or candidate.sentence):
        return True
    if COMPARED.search(before) or OR_LESS.search(after):
        return True
    if candidate.kind != Kind.DATE and INSTRUCTION.search(label or candidate.sentence):
        return True
    if candidate.kind == Kind.LENGTH:
        return (
            bool(THE_GROUND.fullmatch(words.strip(" :=")) or CLEAR_SPACE.search(words))
            or _has_an_odd_size(candidate, words)
            or _is_a_part_or_rule(words)
        )
    if candidate.kind == Kind.AREA:
        return bool(A_GARAGE.search(after))
    if candidate.kind == Kind.COUNT:
        # "Level 1" and "Bed 2" are names, and "(2) windows" counts something else.
        in_brackets = before.endswith("(") and after.startswith(")")
        return in_brackets or bool(A_NAME.search(label or before))
    return False


def _has_an_odd_size(candidate: Candidate, words: str) -> bool:
    size = candidate.converted.high or candidate.converted.value
    if not isinstance(size, float):
        return False
    if candidate.converted.written_unit == "in" and size < 1 and not PLACE.search(words):
        return True  # a gap for air, the thickness of a board
    # A mark such as "average grade 351.2'" is measured from the sea.
    usual = FIELDS["height_ft"]
    return bool(HEIGHT.search(words)) and not usual.low <= size <= usual.high


def _is_a_part_or_rule(words: str) -> bool:
    if RULE.search(words):
        return True
    return bool(HEIGHT.search(words) and PART.search(words) and not WHOLE.search(words))
