"""What every plan reader returns, whether it uses fixed patterns or a trained model.

Each field keeps the evidence for its answer: the exact words, the page, the place, and the line
around them. The person using Zonara confirms every value before any rule is checked.
"""

import json
from collections.abc import Callable
from enum import StrEnum
from typing import Any, Literal

from pydantic import Field, model_validator

from .pdf_text import Segment, UnreadablePdf, read_text
from .plan_schema import FIELDS, CaseMention, Reading, State, Strict

PREDICTION_VERSION = "1.0"


class Status(StrEnum):
    FOUND = "found"  # one value or one range
    NOT_FOUND = "not found"  # nothing in the text looks like this field
    AMBIGUOUS = "ambiguous"  # different values, or a value that could be another field
    UNSUPPORTED = "unsupported"  # the field seems to be there, but the reader cannot read it


STATUS_OF = {
    State.STATED: Status.FOUND,
    State.APPROXIMATE: Status.FOUND,
    State.RANGE: Status.FOUND,
    State.CONFLICTING: Status.AMBIGUOUS,
    State.AMBIGUOUS: Status.AMBIGUOUS,
    State.ABSENT: Status.NOT_FOUND,
}


class FieldPrediction(Strict):
    status: Status
    reading: Reading | None = None  # in the same format as the known answers. None if unsupported
    snippets: list[str] = []  # the line around each mention, in the same order
    reason: str | None = None  # why there is no single value
    # How strongly a trained model prefers this field, from 0 to 1. It is not the chance of being
    # right. Fixed patterns have no score, and leave it out.
    score: float | None = Field(default=None, ge=0, le=1, exclude_if=lambda score: score is None)

    @model_validator(mode="after")
    def parts_agree(self):
        if self.status == Status.UNSUPPORTED:
            if self.reading or not self.reason:
                raise ValueError("An unsupported field has a reason and no reading.")
        elif not self.reading or STATUS_OF.get(self.reading.state) != self.status:
            raise ValueError("The status does not match the reading.")
        elif len(self.snippets) != len(self.reading.mentions):
            raise ValueError("Every mention needs the line around it.")
        return self


class CasesPrediction(Strict):
    """Special cases, such as a shoreline lot. An empty list means the document says none apply."""

    status: Status
    value: list[str] | None = None
    mentions: list[CaseMention] = []
    reason: str | None = None


class Prediction(Strict):
    schema_version: Literal["1.0"] = "1.0"
    reader: str
    pages: int
    failed: str | None = None  # why the whole PDF could not be read
    fields: dict[str, FieldPrediction]
    special_cases: CasesPrediction

    @model_validator(mode="after")
    def has_every_field(self):
        if set(self.fields) != set(FIELDS):
            raise ValueError("Every field must be listed.")
        return self


class ReaderOutput(Strict):
    fields: dict[str, FieldPrediction]
    special_cases: CasesPrediction


Reader = Callable[[list[Segment]], ReaderOutput]


def read_plan(data: bytes, reader: Reader, name: str) -> Prediction:
    """Read one PDF. A file that cannot be read gives no values, and says why."""
    try:
        segments, pages = read_text(data)
    except UnreadablePdf as error:
        nothing: dict[str, Any] = {"status": Status.UNSUPPORTED, "reason": str(error)}
        return Prediction(
            reader=name,
            pages=0,
            failed=str(error),
            fields={field: FieldPrediction(**nothing) for field in FIELDS},
            special_cases=CasesPrediction(**nothing),
        )
    output = reader(segments)
    return Prediction(
        reader=name, pages=pages, fields=output.fields, special_cases=output.special_cases
    )


def json_schema() -> str:
    return json.dumps(Prediction.model_json_schema(), indent=2) + "\n"


if __name__ == "__main__":
    print(json_schema(), end="")
