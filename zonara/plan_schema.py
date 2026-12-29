"""What a plan reader looks for in a PDF, and how each answer is recorded.

The same format describes the known answers of our made-up applications and, later, what the reader
finds. It keeps the words from the page beside the converted value, so nothing is converted
silently. It says nothing about zoning limits: other code decides those.

Print the JSON Schema with: python -m zonara.plan_schema
"""

import json
import re
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator

SCHEMA_VERSION = "1.0"

SQFT_PER_ACRE = 43560


class Kind(StrEnum):
    DATE = "date"
    AREA = "area"
    LENGTH = "length"
    PITCH = "pitch"
    COUNT = "count"
    YES_NO = "yes or no"


class Field(BaseModel):
    """One value to look for. low and high only catch mistakes in made-up data."""

    kind: Kind
    meaning: str
    unit: str | None = None  # the unit of the converted value
    written_units: tuple[str, ...] = ()  # the units that may appear on the page
    low: float | None = None
    high: float | None = None


def _area(meaning, low, high, extra=()):
    units = ("sq ft", *extra)
    return Field(
        kind=Kind.AREA, meaning=meaning, unit="sq ft", written_units=units, low=low, high=high
    )


def _length(meaning, high, low=0):
    units = ("ft", "ft and in", "in")
    return Field(
        kind=Kind.LENGTH, meaning=meaning, unit="ft", written_units=units, low=low, high=high
    )


# The names are the same as in zonara.models.Project.
FIELDS: dict[str, Field] = {
    "application_date": Field(kind=Kind.DATE, meaning="Date the application was submitted"),
    "lot_sqft": _area("Area of the lot", 1000, 20000, extra=("acre",)),
    "main_homes": Field(kind=Kind.COUNT, meaning="Main homes on the lot", low=1, high=4),
    "adus": Field(kind=Kind.COUNT, meaning="ADUs on the lot, with the new cottage", low=1, high=4),
    "bedrooms": Field(kind=Kind.COUNT, meaning="Bedrooms in the cottage", low=0, high=6),
    "cottage_sqft": _area("Gross floor area of the cottage", 100, 4000),
    "total_floor_sqft": _area("Floor area of all buildings together", 200, 12000),
    "covered_sqft": _area("Lot area covered by all buildings", 200, 8000),
    "height_ft": _length("Height of the cottage", 60, low=6),
    "roof_rise_per_12": Field(
        kind=Kind.PITCH, meaning="Roof rise for every 12 of run", unit="per 12", low=0, high=24
    ),
    "front_setback_ft": _length("Cottage to the front lot line", 200),
    "side_setback_average_ft": _length("Cottage to the side lot line, average", 60),
    "side_setback_narrowest_ft": _length("Cottage to the side lot line, narrowest", 60),
    "rear_setback_ft": _length("Cottage to the rear lot line", 100),
    "rear_on_alley": Field(kind=Kind.YES_NO, meaning="Is the rear lot line on an alley?"),
    "building_gap_ft": _length("Gap between the house and the cottage", 100),
}


class State(StrEnum):
    STATED = "stated"  # one clear value, even if it is written more than once
    APPROXIMATE = "approximate"  # one value, written as "about" or similar
    RANGE = "range"  # a lowest and a highest value
    CONFLICTING = "conflicting"  # different values in different places
    AMBIGUOUS = "ambiguous"  # a value is there, but not which field it belongs to
    ILLEGIBLE = "illegible"  # the field is there, but its value cannot be read
    ABSENT = "absent"  # not in the document


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


Value = bool | int | float | date | None
Box = tuple[float, float, float, float]  # left, bottom, right, top, in PDF points


class Mention(Strict):
    """One place in the document that gives a value."""

    text: str | None  # exactly as written. None means that it cannot be read
    page: int  # starting at 1
    boxes: list[Box]  # one for each line of text
    written_unit: str | None = None
    value: Value = None  # converted from the text
    low: float | None = None
    high: float | None = None
    approximate: bool = False
    could_be: list[str] = []  # the possible fields, if this is unclear


class Reading(Strict):
    """Everything the document says about one field."""

    state: State
    value: Value = None  # only for stated and approximate
    low: float | None = None  # only for a range
    high: float | None = None
    mentions: list[Mention] = []

    @model_validator(mode="after")
    def state_matches_content(self):
        has_value, has_range = self.value is not None, self.low is not None
        if has_value != (self.state in (State.STATED, State.APPROXIMATE)):
            raise ValueError("Only stated and approximate fields have one value.")
        if has_range != (self.state == State.RANGE) or has_range != (self.high is not None):
            raise ValueError("Only a range has a low and a high value.")
        if bool(self.mentions) == (self.state == State.ABSENT):
            raise ValueError("An absent field has no mentions, and every other field has one.")
        if self.state == State.CONFLICTING and len({str(m.value) for m in self.mentions}) < 2:
            raise ValueError("Conflicting mentions must have different values.")
        return self


class CaseMention(Strict):
    text: str
    page: int
    boxes: list[Box]
    case: str | None  # None is a statement that no special case applies


class SpecialCases(Strict):
    """Conditions such as a shoreline lot. An empty list means the document says none apply."""

    state: Literal["stated", "absent"]
    value: list[str] | None = None
    mentions: list[CaseMention] = []


class Document(Strict):
    """The answers for one PDF."""

    schema_version: Literal["1.0"] = "1.0"
    id: str
    split: Literal["train", "validation", "practice"]
    layout: str
    pages: int
    text_layer: bool  # False means that the pages are only pictures, like a scan
    conditions: list[str]  # what makes this document harder to read
    fields: dict[str, Reading]
    special_cases: SpecialCases

    @model_validator(mode="after")
    def has_every_field(self):
        if set(self.fields) != set(FIELDS):
            raise ValueError("Every field must be listed, even if it is absent.")
        return self

    def project_facts(self) -> dict:
        """The single values, in the form that zonara.models.Project accepts."""
        facts: dict = {name: r.value for name, r in self.fields.items() if r.value is not None}
        if self.special_cases.value is not None:
            facts["special_cases"] = self.special_cases.value
        return facts


class Converted(BaseModel):
    written_unit: str | None = None
    value: Value = None
    low: float | None = None
    high: float | None = None
    approximate: bool = False


NUMBER = r"\d[\d,]*(?:\.\d+)?|\.\d+"
FRACTIONS = {"¼": "1/4", "½": "1/2", "¾": "3/4", "⅛": "1/8", "⅜": "3/8", "⅝": "5/8", "⅞": "7/8"}
# Inches are often written with a fraction: 7 1/4, 7-1/4 or 7¼.
MIXED_NUMBER = rf"\d+(?:[ -]\d+[/⁄]\d+| ?[{''.join(FRACTIONS)}])|{NUMBER}"
APPROXIMATE = re.compile(
    r"^(?:about|approx\.?|approximately|roughly|around|~|\+/-|±)\s*|\s*(?:±|\+/-)$", re.I
)
UNITS = {
    "sq ft": r"(?:sf|sq\.? ?ft\.?|square feet|ft²)",
    "acre": r"(?:acres?|ac\.?)",
    "ft": r"(?:['’′]|ft\.?|feet)",
    "in": r"(?:[\"”″]|in\.?|inches)",
}
DATE_FORMATS = ("%B %d, %Y", "%b %d, %Y", "%m/%d/%Y", "%Y-%m-%d", "%d %B %Y")


class CannotConvert(ValueError):
    pass


def convert(kind: Kind, text: str) -> Converted:
    """Turn the words on the page into a value, and say which unit they used."""
    words = APPROXIMATE.sub("", text.strip()).strip()
    approximate = words != text.strip()
    if kind in (Kind.AREA, Kind.LENGTH):
        parts = re.split(r"\s+to\s+|\s*–\s*", words)
        if len(parts) == 2:
            high, unit = _measure(kind, parts[1])
            bare = re.fullmatch(NUMBER, parts[0])  # "22 to 24 ft" gives the unit once
            low, _ = _measure(kind, parts[0] + (" " + unit if bare else ""))
            if low >= high:
                raise CannotConvert(text)
            return Converted(written_unit=unit, low=low, high=high, approximate=approximate)
        value, unit = _measure(kind, words)
        return Converted(written_unit=unit, value=value, approximate=approximate)
    return Converted(value=_simple(kind, words), approximate=approximate)


def _measure(kind: Kind, words: str) -> tuple[float, str]:
    if kind == Kind.LENGTH:
        both = re.fullmatch(
            rf"({NUMBER}) ?{UNITS['ft']}[ -]*({MIXED_NUMBER}) ?{UNITS['in']}", words, re.I
        )
        if both:
            return float(_number(both[1]) + _mixed(both[2]) / 12), "ft and in"
    for unit in ("ft", "in") if kind == Kind.LENGTH else ("sq ft", "acre"):
        pattern = MIXED_NUMBER if unit == "in" else NUMBER
        match = re.fullmatch(rf"({pattern}) ?{UNITS[unit]}", words, re.I)
        if match:
            number = _mixed(match[1])
            number = number / 12 if unit == "in" else number
            return float(number * SQFT_PER_ACRE if unit == "acre" else number), unit
    raise CannotConvert(words)


def _number(text: str) -> Decimal:
    return Decimal(text.replace(",", ""))


def _mixed(text: str) -> Decimal:
    """7 1/4, 7-1/4 and 7¼ are all 7.25."""
    for sign, words in FRACTIONS.items():
        text = text.replace(sign, " " + words)
    parts = re.fullmatch(r"(\d+)[ -]+(\d+)[/⁄](\d+)", text)
    if not parts:
        return _number(text)
    whole, above, below = (Decimal(part) for part in parts.groups())
    if not 0 < above < below:
        raise CannotConvert(text)
    return whole + above / below


def _simple(kind: Kind, words: str):
    if kind == Kind.DATE:
        for form in DATE_FORMATS:
            try:
                return datetime.strptime(words, form).date()
            except ValueError:
                continue
    elif kind == Kind.PITCH:
        match = re.fullmatch(rf"({NUMBER})(?: ?[:/] ?| in )12", words)
        if match:
            return float(_number(match[1]))
    elif kind == Kind.COUNT and re.fullmatch(r"\d{1,2}", words):
        return int(words)
    elif kind == Kind.YES_NO and words.lower() in ("yes", "y", "no", "n"):
        return words.lower().startswith("y")
    raise CannotConvert(words)


def json_schema() -> str:
    schema = Document.model_json_schema()
    schema["x-fields"] = {name: field.model_dump(mode="json") for name, field in FIELDS.items()}
    return json.dumps(schema, indent=2) + "\n"


if __name__ == "__main__":
    print(json_schema(), end="")
