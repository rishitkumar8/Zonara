"""Finds a typed address in the city's address list. The user always picks the match."""

import re

from pydantic import BaseModel

from .city_map import ADDRESSES, ask

MAX_MATCHES = 20
NOT_IN_USE = ("RETIRED", "CANCELED")

# The city mostly writes short forms, such as "5614 22ND AVE NW", but not always, as in
# "7300 EAST GREEN LAKE DR N". Both sides are shortened before they are compared.
SHORT = {
    "STREET": "ST", "AVENUE": "AVE", "AV": "AVE", "PLACE": "PL", "DRIVE": "DR", "ROAD": "RD",
    "BOULEVARD": "BLVD", "LANE": "LN", "COURT": "CT", "CIRCLE": "CIR", "TERRACE": "TER",
    "PARKWAY": "PKWY", "SAINT": "ST", "MOUNT": "MT", "NORTH": "N", "SOUTH": "S", "EAST": "E",
    "WEST": "W", "NORTHWEST": "NW", "NORTHEAST": "NE", "SOUTHWEST": "SW", "SOUTHEAST": "SE",
    "FIRST": "1ST", "SECOND": "2ND", "THIRD": "3RD", "FOURTH": "4TH", "FIFTH": "5TH",
    "SIXTH": "6TH", "SEVENTH": "7TH", "EIGHTH": "8TH", "NINTH": "9TH", "TENTH": "10TH",
}  # fmt: skip
KING = re.compile(r"\b(?:MLK|(?:MARTIN LUTHER|M L) KING)(?: JR)?\b")
UNIT = re.compile(r"(?:\b(?:APT|APARTMENT|UNIT|SUITE|STE)\b\.?|#)\s*[\w-]+")
STATE = re.compile(r"\s(?:WASHINGTON|WA)$")


class BadAddress(ValueError):
    """The message is for the user."""


class Search(BaseModel):
    house: str  # such as 5614 or 8521A
    street: list[str]
    zip: str | None = None
    left_out: str | None = None  # a flat or unit, which the city's list does not have

    @property
    def text(self) -> str:
        return " ".join([self.house, *self.street])


class Match(BaseModel):
    id: int
    address: str
    zip: str
    exact: bool  # every word is the same as what the user typed


class Matches(BaseModel):
    searched: str
    left_out: str | None
    matches: list[Match]
    more: bool  # there are others that are not in the list
    outside: bool = False  # the only matches are in another city
    not_in_use: bool = False  # the only matches are addresses that the city has retired


def understand(typed: str) -> Search:
    text = " ".join(typed.upper().split())
    unit = UNIT.search(text)
    if unit:
        text = text.replace(unit[0], " ")
    text = " ".join(re.sub(r"[.']", "", text).replace(",", " , ").split())
    zip_code = re.search(r"\b(98\d{3})(?:-\d{4})?$", text)
    if zip_code:
        text = text[: zip_code.start()].strip(" ,")
    text = STATE.sub("", re.sub(r"(?:,| )(?: ?)(?:USA|UNITED STATES)$", "", text)).strip(" ,")
    text = re.sub(r"(?:,| )\s?SEATTLE$", "", text).strip(" ,")
    text = " ".join(text.replace(",", " ").split())
    if not re.fullmatch(r"[A-Z0-9 -]+", text):
        raise BadAddress("Use only letters and numbers, such as 5614 22nd Ave NW.")
    house, _, street = text.partition(" ")
    if not re.fullmatch(r"\d{1,5}[A-Z]?", house) or not re.search(r"[A-Z0-9]", street):
        raise BadAddress("Enter a house number and a street, such as 5614 22nd Ave NW.")
    return Search(
        house=house,
        street=_short(KING.sub("M L KING JR", street.replace("-", " "))),
        zip=zip_code[1] if zip_code else None,
        left_out=unit[0].strip() if unit else None,
    )


def find(typed: str) -> Matches:
    search = understand(typed)
    # Ask for one telling word of the street, and compare the rest here. Only capital letters,
    # digits and spaces get this far, so nothing can end the quotation.
    can_differ = {word for word in SHORT.values() if word.isalpha()}
    telling = [word for word in search.street if word not in can_differ] or [""]
    pattern = f"{search.house} %{max(telling, key=len)}%"
    found = ask(
        ADDRESSES,
        where=f"MAF_ADDRESS LIKE '{pattern}'",
        outFields="MAF_ID,MAF_ADDRESS,CITY,ZIP,DCLUSTAT",
        returnGeometry="false",
        orderByFields="MAF_ADDRESS",
    )
    rows = [row["attributes"] for row in found]
    rows = [row for row in rows if _has_words(row["MAF_ADDRESS"], search)]
    if search.zip and any(row["ZIP"] == search.zip for row in rows):
        rows = [row for row in rows if row["ZIP"] == search.zip]
    here = [row for row in rows if row["CITY"] == "SEATTLE"]
    used = [row for row in here if row["DCLUSTAT"] not in NOT_IN_USE]
    matches = [
        Match(
            id=row["MAF_ID"],
            address=row["MAF_ADDRESS"],
            zip=row["ZIP"] or "",
            exact=_short(row["MAF_ADDRESS"]) == [search.house, *search.street]
            and search.zip in (None, row["ZIP"]),
        )
        for row in used
    ]
    matches.sort(key=lambda match: not match.exact)
    return Matches(
        searched=search.text,
        left_out=search.left_out,
        matches=matches[:MAX_MATCHES],
        more=len(matches) > MAX_MATCHES,
        outside=bool(rows) and not here,
        not_in_use=bool(here) and not used,
    )


def _short(text: str) -> list[str]:
    return [SHORT.get(word, word) for word in text.split()]


def _has_words(address: str | None, search: Search) -> bool:
    """Whole words in the same order, so "PINE ST" does not find "PINECREST"."""
    words = iter(_short(address or ""))
    return all(word in words for word in [search.house, *search.street])
