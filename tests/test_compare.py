"""Check how the causes of mistakes are counted. The numbers in the report depend on it."""

import pytest

from evaluation.compare import (
    FAMILIAR,
    NEW_ORDER,
    NEW_WORDS,
    SPELLING,
    TAKEN,
    UNCLEAR_PAGE,
    UNRELATED,
    Known,
    Value,
    cause,
    wording,
)
from zonara.candidates import Candidate
from zonara.plan_schema import Converted, Kind, State
from zonara.trained_reader import NOT_AN_ANSWER, clue_for


def candidate(label: str) -> Candidate:
    return Candidate(
        Kind.LENGTH, "5 ft", Converted(value=5.0), 1, (0, 0, 1, 1), "5 ft", "", "", label, ""
    )


KNOWN = Known(
    frozenset({clue_for(candidate("Rear yard")), clue_for(candidate("Building height"))}),
    frozenset({"rear", "yard", "building", "height"}),
)


@pytest.mark.parametrize(
    ("label", "expected"),
    [
        ("Rear yard", FAMILIAR),
        ("Yard height", NEW_ORDER),
        ("Back yard", NEW_WORDS),
        ("Raer yard", SPELLING),
    ],
)
def test_wording(label, expected):
    assert wording(clue_for(candidate(label)), KNOWN) == expected


def value(label, truth, said, sure=True):
    return Value(candidate(label), (truth,), said, sure)


REAR, FRONT = "rear_setback_ft", "front_setback_ft"


@pytest.mark.parametrize(
    ("state", "values", "expected"),
    [
        (State.CONFLICTING, [], UNCLEAR_PAGE),
        (State.STATED, [value("Back yard", REAR, [])], NEW_WORDS),
        # One possible field, but with a score that is too low, is still a miss.
        (State.STATED, [value("Back yard", REAR, [REAR], sure=False)], NEW_WORDS),
        (State.STATED, [value("Rear yard", REAR, [REAR]), value("Back", FRONT, [REAR])], TAKEN),
        (State.ABSENT, [value("Fence", NOT_AN_ANSWER, [REAR])], UNRELATED),
    ],
)
def test_cause(state, values, expected):
    assert cause(REAR, state, values, KNOWN) == expected
