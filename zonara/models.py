"""The facts about a project, and the results of checking them."""

from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator

# Decimal keeps numbers such as 4.85 exact, so results at a limit are reliable.
# The digit limits reject numbers such as 1e999999, which would be slow to print.
Number = Annotated[Decimal, Field(max_digits=12, decimal_places=4)]
Area = Number
Feet = Number
Count = Annotated[int, Field(le=100)]


class Status(StrEnum):
    PASS = "pass"
    PROBLEM = "problem found"
    MISSING = "information missing"
    REVIEW = "needs a person"


class Project(BaseModel):
    """Anything left as None is reported as missing, never guessed."""

    model_config = ConfigDict(extra="forbid")

    application_date: date | None = None
    special_cases: list[str] | None = None  # [] means "I checked, and none apply"

    lot_sqft: Area | None = Field(None, gt=0)
    main_homes: Count | None = Field(None, ge=1)
    adus: Count | None = Field(None, ge=1)  # includes the new cottage
    bedrooms: Count | None = Field(None, ge=0)
    cottage_sqft: Area | None = Field(None, gt=0)
    total_floor_sqft: Area | None = Field(None, gt=0)  # every building on the lot
    covered_sqft: Area | None = Field(None, gt=0)  # every building on the lot

    height_ft: Feet | None = Field(None, gt=0)
    roof_rise_per_12: Number | None = Field(None, ge=0)  # 0 means a flat roof

    front_setback_ft: Feet | None = Field(None, ge=0)
    side_setback_average_ft: Feet | None = Field(None, ge=0)
    side_setback_narrowest_ft: Feet | None = Field(None, ge=0)
    rear_setback_ft: Feet | None = Field(None, ge=0)
    rear_on_alley: bool | None = None
    building_gap_ft: Feet | None = Field(None, ge=0)

    @model_validator(mode="after")
    def side_setbacks_agree(self):
        average, narrowest = self.side_setback_average_ft, self.side_setback_narrowest_ft
        if average is not None and narrowest is not None and narrowest > average:
            raise ValueError("The narrowest side setback cannot be larger than the average.")
        return self

    @property
    def units(self) -> int:
        """Homes on the lot. The city counts ADUs as homes here."""
        return self.main_homes + self.adus


class Result(BaseModel):
    rule_id: str
    name: str
    status: Status
    message: str
    missing_facts: list[str] = []
    actual: float | None = None
    limit: float | None = None
    fix: str | None = None  # the smallest change that would pass this rule
    section: str
    quote: str
    source_url: str  # opens the ordinance at the page with the rule
    rule_confirmed: bool  # has a person compared this rule with the current code?


class Report(BaseModel):
    status: Status
    message: str
    results: list[Result] = []
