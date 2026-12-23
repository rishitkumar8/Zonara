"""Invents a project, and decides how clearly the document will say each fact."""

import random
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, timedelta

from zonara.plan_schema import FIELDS, CaseMention, Kind, Mention, convert

from .wording import FIRMS, FIRST_NAMES, STREETS, SURNAMES, TOWNS, Wording

# What makes a document harder, and how many documents have it.
CONDITIONS = {
    "missing fields": None,  # follows from the facts
    "repeated values": 0.30,
    "approximate value": 0.10,
    "range": 0.08,
    "conflicting values": 0.06,
    "ambiguous label": 0.06,
    "illegible value": 0.07,
    "misspelled label": 0.10,
    "competing numbers": 0.60,
    "scanned page": 0.05,
}


@dataclass
class Item:
    """One thing to write: a label with a value, or a sentence around a value."""

    label: str
    before: str
    after: str
    mention: Mention | None  # None is a number that is not an answer
    text: str | None  # None is drawn as a smudge
    field: str | None = None


@dataclass
class Project:
    items: list[Item]  # one for each fact, and the decoys
    repeats: list[Item]  # values that are given a second time
    cases: list[CaseMention]
    said_no_cases: bool
    conditions: set[str] = field(default_factory=set)


def invent(rng: random.Random, wording: Wording, always: str | None = None) -> Project:
    """`always` is a condition that this document has whatever the random numbers say."""
    values = _values(rng)
    conditions = {name for name, share in CONDITIONS.items() if share and rng.random() < share}
    conditions |= {always} if always else set()
    free = list(values)  # the facts that nothing special has happened to yet
    rng.shuffle(free)
    items, repeats = [], []

    def take(kinds) -> str | None:
        for name in free:
            if FIELDS[name].kind in kinds:
                free.remove(name)
                return name
        conditions.discard(current)
        return None

    current = "ambiguous label"
    if current in conditions:
        label, fields = rng.choice(wording.vague)
        name = next((name for name in free if name in fields), None)
        # Leave out a second field too, so that nobody can work out the answer.
        other = next((n for n in fields if n != name and n not in free), None) or next(
            (n for n in free if n in fields and n != name), None
        )
        if name and other:
            free = [n for n in free if n not in (name, other)]
            could_be = [n for n in fields if n not in free]
            text = write_value(rng, name, values[name])
            mention = _mention(name, text, could_be=could_be)
            items.append(Item(label, f"{label}: ", _ending(text), mention, text, name))
            for gone in could_be:
                values.pop(gone, None)
        else:
            conditions.discard(current)

    measured = (Kind.AREA, Kind.LENGTH)
    current = "approximate value"
    if current in conditions and (name := take(measured)):
        text = write_value(rng, name, values[name])
        about = rng.choice(["about {}", "approx. {}", "~{}", "roughly {}", "{} ±"])
        items.append(_item(rng, wording, name, about.format(text)))
    current = "range"
    if current in conditions and (name := take(measured)):
        low, step = values[name], 1 if FIELDS[name].kind == Kind.LENGTH else 20
        high = low + rng.randint(1, 5) * step
        if FIELDS[name].kind == Kind.AREA:
            text = f"{low:,} to {high:,} {rng.choice(['SF', 'sq. ft.', 'square feet'])}"
        else:
            text = rng.choice([f"{low:g} to {high:g} ft", f"{low:g}' to {high:g}'"])
        items.append(_item(rng, wording, name, text))
    current = "illegible value"
    if current in conditions and (name := take(tuple(Kind))):
        item = _item(rng, wording, name, write_value(rng, name, values[name]))
        item.text, item.mention = None, Mention(text=None, page=1, boxes=[])
        items.append(item)
    current = "conflicting values"
    if current in conditions and (name := take((*measured, Kind.COUNT))):
        low = FIELDS[name].kind == Kind.COUNT
        other = values[name] + (1 if low else rng.randint(1, 9))
        pair = [values[name], other]
        rng.shuffle(pair)
        items.append(_item(rng, wording, name, write_value(rng, name, pair[0], exact=True)))
        repeats.append(_item(rng, wording, name, write_value(rng, name, pair[1], exact=True)))
    current = "repeated values"
    for _ in range(rng.randint(1, 3) if current in conditions else 0):
        if name := take(tuple(Kind)):
            for group in (items, repeats):
                text = write_value(rng, name, values[name], exact=True)
                group.append(_item(rng, wording, name, text))

    items += [_item(rng, wording, name, write_value(rng, name, values[name])) for name in free]
    items.sort(key=lambda item: list(FIELDS).index(str(item.field)))
    if rng.random() < 0.6:
        rng.shuffle(items)

    if "competing numbers" in conditions:
        for label, kind in rng.sample(wording.decoys, rng.randint(1, 4)):
            text = _decoy(rng, kind)
            place = rng.randrange(len(items) + 1)
            items.insert(place, Item(label, f"{label}: ", _ending(text), None, text))
    if "misspelled label" in conditions:
        _misspell(rng, rng.choice([item for item in items if item.field]))
    if len({item.field for item in items if item.field}) < len(FIELDS):
        conditions.add("missing fields")

    cases, said_no_cases = [], False
    roll = rng.random()
    if roll < 0.55:
        said_no_cases = True
        cases = [CaseMention(text=rng.choice(wording.no_cases), page=1, boxes=[], case=None)]
    elif roll < 0.85:
        for case in rng.sample(sorted(wording.cases), rng.choice([1, 1, 2])):
            text = rng.choice(wording.cases[case])
            cases.append(CaseMention(text=text, page=1, boxes=[], case=case))
    return Project(items, repeats, cases, said_no_cases, conditions)


def _values(rng: random.Random) -> dict:
    """Plausible sizes. Some break the city's rules, because real applications do too."""

    def feet(low, high):  # whole or half feet
        return rng.choice([float(rng.randint(low, high)), rng.randint(low * 2, high * 2) / 2])

    lot_w, lot_d = rng.choice([25, 30, 40, 45, 50, 60, 75]), rng.randint(80, 160)
    floors = rng.choice([1, 1, 2])
    width, depth = rng.randint(14, 28), rng.randint(16, 38)
    house_w, house_d = rng.randint(18, 40), rng.randint(24, 50)
    narrowest = feet(0, 9)
    values = {
        "application_date": date(2026, 1, 21) + timedelta(days=rng.randrange(700)),
        "lot_sqft": lot_w * lot_d + rng.choice([0, 0, rng.randint(1, 99)]),
        "main_homes": rng.choice([1, 1, 1, 1, 2]),
        "adus": rng.choice([1, 1, 1, 2, 2, 3]),
        "bedrooms": rng.choice([0, 1, 1, 2, 2, 3, 4]),
        "cottage_sqft": width * depth * floors,
        "total_floor_sqft": width * depth * floors + house_w * house_d * rng.choice([1, 2]),
        "covered_sqft": width * depth + house_w * house_d + rng.randrange(400),
        "height_ft": feet(12, 40),
        "roof_rise_per_12": rng.choice([0, 1, 2, 3, 4, 4, 5, 6, 8, 10, 12]),
        "front_setback_ft": feet(8, 95),
        "side_setback_average_ft": narrowest + rng.choice([0, 0, 0.5, 1, 2]),
        "side_setback_narrowest_ft": narrowest,
        "rear_setback_ft": feet(0, 25),
        "rear_on_alley": rng.random() < 0.35,
        "building_gap_ft": feet(2, 30),
    }
    return {name: value for name, value in values.items() if rng.random() >= 0.12}


def write_value(rng: random.Random, name: str, value, exact: bool = False) -> str:
    """Write a value in one of the ways that people write it. An exact value uses no acres, because
    acres are rounded and would not agree with the same area in square feet."""
    kind = FIELDS[name].kind
    if kind == Kind.DATE:
        return rng.choice(
            [
                f"{value:%B} {value.day}, {value.year}",
                f"{value:%b} {value.day}, {value.year}",
                f"{value.month}/{value.day}/{value.year}",
                f"{value:%Y-%m-%d}",
            ]
        )
    if kind == Kind.YES_NO:
        return rng.choice([("Yes", "No"), ("YES", "NO"), ("Y", "N")])[not value]
    if kind == Kind.PITCH:
        return rng.choice([f"{value}:12", f"{value}/12", f"{value} in 12"])
    if kind == Kind.AREA:
        if name == "lot_sqft" and not exact and rng.random() < 0.08:
            return f"{value / 43560:.3f} {rng.choice(['acres', 'acre', 'ac'])}"
        number = rng.choice([f"{value:,}", f"{value:,}", str(value)])
        return number + rng.choice([" SF", " sq. ft.", " square feet", " sf", " ft²"])
    if kind == Kind.LENGTH:
        whole, inches = int(value), round((value - int(value)) * 12)
        if rng.random() < 0.05:
            return f"{value * 12:g} {rng.choice(['in', 'inches', 'in.'])}"
        return rng.choice(
            [
                f"{value:g}'",
                f"{whole}'-{inches}\"",
                f"{value:g} feet",
                f"{value:.1f} ft",
                f"{whole} ft {inches} in" if inches else f"{whole} ft",
            ]
        )
    return str(value)


def _mention(name: str, text: str, could_be: Iterable[str] = ()) -> Mention:
    """The converted value comes from the words on the page, so both always agree."""
    found = convert(FIELDS[name].kind, text)
    return Mention(text=text, page=1, boxes=[], could_be=list(could_be), **found.model_dump())


def _item(rng: random.Random, wording: Wording, name: str, text: str) -> Item:
    before, after = rng.choice(wording.sentences[name]).split("{}")
    after = _ending(text, after)
    return Item(rng.choice(wording.labels[name]), before, after, _mention(name, text), text, name)


def _ending(text: str, after: str = ".") -> str:
    """A value such as "900 sq. ft." already ends the sentence."""
    return "" if after == "." and text.endswith(".") else after


def _decoy(rng: random.Random, kind: str) -> str:
    if kind == "count":
        return str(rng.randint(2, 6))
    if kind == "pitch":
        return f"{rng.randint(3, 12)}:12"
    if kind == "area":
        return f"{rng.randint(60, 420)} {rng.choice(['SF', 'sq. ft.', 'sq ft'])}"
    return rng.choice([f"{rng.randint(4, 34)}'", f"{rng.randint(4, 34)} ft"])


def _misspell(rng: random.Random, item: Item) -> None:
    """Swap two letters inside the longest word."""

    def swap(words: str) -> str:
        longest = max(words.split(), key=len, default="")
        if len(longest) < 5:
            return words
        at = rng.randrange(1, len(longest) - 2)
        wrong = longest[:at] + longest[at + 1] + longest[at] + longest[at + 2 :]
        return words.replace(longest, wrong, 1)

    item.label, item.before = swap(item.label), swap(item.before)


def distraction(rng: random.Random, wording: Wording) -> str:
    return rng.choice(wording.distractions).format(
        b=rng.randrange(10**4),
        c=rng.randrange(100),
        y=rng.randint(1905, 2005),
        h=rng.randint(16, 35),
        s=rng.randint(10, 30),
        q=rng.randint(60, 200),
        f=rng.randint(3, 7),
        e=rng.choice([4, 8]),
        r=rng.randint(2, 6),
        p=rng.randint(16, 20),
        i=rng.randint(12, 36),
        g=rng.choice([100, 200, 400]),
    )


def person(rng: random.Random) -> dict[str, str]:
    """An invented applicant. The towns, streets and surnames do not exist."""
    return {
        "name": f"{rng.choice(FIRST_NAMES)} {rng.choice(SURNAMES)}",
        "address": f"{rng.randint(10, 999)} {rng.choice(STREETS)}, {rng.choice(TOWNS)}",
        "firm": rng.choice(FIRMS),
    }
