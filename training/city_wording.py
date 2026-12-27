"""Extra words for training: how the City of Seattle itself names each quantity.

The made-up training pages have only 3 to 5 labels and 2 or 3 sentences for each field, so the model
did not know many ordinary words. These phrases widen its vocabulary without changing those pages.

The rule for this list: take the names that these five city documents use for our fields, and
nothing else. The documents were chosen before the new model was scored. Never add a phrase because
a validation, practice or test page uses it, and never take one from a real plan.
"""

from dataclasses import dataclass

from dataset.wording import TRAIN
from zonara.plan_schema import FIELDS
from zonara.trained_reader import Clue, words

from .examples import Example

# Read in December 2026.
SOURCES = {
    "tip 116B": "https://www.seattle.gov/DPD/Publications/CAM/cam116b.pdf",
    "zone standards": "https://www.seattle.gov/documents/departments/opcd/seattleplan/"
    "oneseattleplanupdatednrzonestandardsjanuary2026.pdf",
    "drawing standards": "https://seattle.gov/Documents/Departments/SDCI/Forms/"
    "ConstPermitStandardsNewSFDuplex.pdf",
    "ordinance 127211": "https://clerk.seattle.gov/~archives/Ordinances/Ord_127211.pdf",
    "ordinance 127376": "https://clerk.seattle.gov/~archives/Ordinances/Ord_127376.pdf",
}


@dataclass(frozen=True)
class Phrase:
    text: str
    fields: tuple[str, ...]  # more than one if the city's words do not say which
    source: str


def _named(source: str, *pairs: tuple[str, str]) -> list[Phrase]:
    return [Phrase(text, tuple(fields.split()), source) for text, fields in pairs]


PHRASES = [
    *_named(
        "tip 116B",
        ("number of ADUs proposed", "adus"),
        ("sleeping rooms", "bedrooms"),
        ("size of a DADU", "cottage_sqft"),
        ("total floor area on the lot", "total_floor_sqft"),
        ("total lot coverage for the site", "covered_sqft"),
        ("height of a DADU", "height_ft"),
        ("rear yard", "rear_setback_ft"),
        ("an alley abutting on that side", "rear_on_alley"),
    ),
    *_named(
        "zone standards",
        ("lot coverage", "covered_sqft"),
        ("front setback", "front_setback_ft"),
        ("side setback", "side_setback_average_ft side_setback_narrowest_ft"),
        ("rear setback", "rear_setback_ft"),
        ("separation between buildings", "building_gap_ft"),
        ("the rear setback abuts an alley", "rear_on_alley"),
    ),
    *_named(
        "drawing standards",
        ("proposed lot coverage", "covered_sqft"),
        ("proposed structure height", "height_ft"),
        ("pitch of roof", "roof_rise_per_12"),
        ("distances between structures on property", "building_gap_ft"),
    ),
    *_named(
        "ordinance 127211",
        ("a permit application is submitted", "application_date"),
        ("number of accessory dwelling units", "adus"),
        ("number of bedrooms", "bedrooms"),
        ("gross floor area of an accessory dwelling unit", "cottage_sqft"),
        ("separated from its principal dwelling unit by", "building_gap_ft"),
    ),
    *_named(
        "ordinance 127376",
        ("lot area", "lot_sqft"),
        ("lot size", "lot_sqft"),
        ("area of the lot", "lot_sqft"),
        ("number of principal dwelling units", "main_homes"),
        ("floor area of all structures on the lot", "total_floor_sqft"),
        ("structure height", "height_ft"),
        ("pitched roof", "roof_rise_per_12"),
        ("distance from the front lot line to the structure", "front_setback_ft"),
        ("rear lot line abuts an alley", "rear_on_alley"),
    ),
]


def examples(training: list[Example]) -> list[Example]:
    """Each phrase once as a label and once as a sentence.

    A phrase counts as often as an average wording of its field in the training pages, so that the
    city's words weigh neither more nor less than ours.
    """
    seen = {name: sum(example.fields == (name,) for example in training) for name in FIELDS}
    found = []
    for phrase in PHRASES:
        name = phrase.fields[0]
        times = seen[name] / (len(TRAIN.labels[name]) + len(TRAIN.sentences[name]))
        kind, near = FIELDS[name].kind.value, words(phrase.text)
        for clue in (Clue(kind, near, (), (), (), ()), Clue(kind, (), near, (), (), near)):
            found += [Example(clue, phrase.fields, phrase.source)] * max(1, round(times / 2))
    return found
