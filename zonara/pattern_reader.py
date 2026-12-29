"""The baseline plan reader: fixed word patterns, with no training.

It is the score that a trained model has to beat. It never picks between two different values, and
it never fills in a value that is not on the page.

The patterns come from the training pages and common permit words. Do not change them to fit the
practice PDFs: see docs/baseline.md.
"""

import re
from collections import defaultdict
from collections.abc import Sequence
from typing import Any

from .candidates import (
    BLANK,
    PATTERN,
    Candidate,
    Sentence,
    find_candidates,
    find_sentences,
)
from .drawing_details import is_a_detail
from .pdf_text import Segment
from .plan_schema import FIELDS, CaseMention, Kind, Mention, Reading, State
from .prediction import (
    STATUS_OF,
    CasesPrediction,
    FieldPrediction,
    Prediction,
    ReaderOutput,
    Status,
    read_plan,
)

NAME = "fixed patterns 4"  # 2 and 3 together

NEW = (
    r"\bdadu\b|cottage|backyard|\bnew\b|proposed (?:unit|building|home|house|structure)"
    r"|accessory (?:dwelling|unit|building|structure)|detached (?:unit|dwelling|adu)"
    r"|(?:guest|carriage|laneway) house"
    r"|\b(?:little|small|tiny|second|rear|back|garden) (?:house|home)\b"
)
HOUSE = r"\b(?:house|home|residence|main dwelling)(?:'s)?\b"
HOUSE_FIRST = rf"(?:the |our )?(?:main |existing |principal |primary )?{HOUSE}(?! (?:and|to)\b)"
OTHER_THINGS = (
    r"\b(?:sheds?|garage|carport|fence|decks?|driveway|parking|eaves?|porch(?:es)?|patio|paving"
    r"|lawn|garden(?! (?:house|home))|trees?|retaining walls?"
    r"|sewer|ceiling|scale|parcel no|built|amps?|street width|alley width)\b"
)
# Another property. The word "neighborhood" is not here, because it is in the name of a zone.
NEIGHBOR = (
    r"\bnext[ -]door\b|\bneighbou?r(?:s|ing)?\b|\babutters?\b"
    r"|\bacross the (?:street|alley|road)\b"
    r"|\b(?:lot|property|parcel|house|home|building|cottage) (?:to|on) the (?:north|south|east|west)\b"
    r"|\b(?:adjacent|adjoining|abutting|nearby|surrounding) (?:\w+ )?"
    r"(?:lots?|propert(?:y|ies)|parcels?|houses?|homes?|buildings?|cottages?|residences?|dadus?)\b"
)
# The building that is there today, without the word "house". HOUSE covers the others.
EXISTING = (
    r"\b(?:main|existing|principal|primary|original) (?:\w+ )?"
    r"(?:building|bldg|structure|dwelling|unit)\b"
    r"|\b(?:building|bldg|structure),? \(?existing\b|\bsfr\b"
)
# Fields that a neighbor has too. Not setbacks: "5 ft to the neighbor's lot line" is about our lot.
ABOUT_A_PROPERTY = {
    "lot_sqft", "cottage_sqft", "total_floor_sqft", "covered_sqft", "height_ft", "roof_rise_per_12",
    "bedrooms",
}  # fmt: skip
TOGETHER = r"total|combined|together|\ball\b|every|\bsum\b|whole|\bboth\b|entire"

SETBACKS = (
    "front_setback_ft",
    "side_setback_average_ft",
    "side_setback_narrowest_ft",
    "rear_setback_ft",
)
SIDES = SETBACKS[1:3]
AVERAGE = r"\b(?:averaged?|avg|mean|typical)\b"
NARROWEST = r"\b(?:narrow\w*|minimum|min|least|closest|nearest|tightest|smallest|shortest)\b"
EDGE = r"(?:lot |property )?(?:line|boundary)"

# For each kind of value: the words that must be there, the words that must not be there, and the
# fields it can be. The first line that matches wins. With more than one field, the label is vague.
RULES: dict[Kind, list[tuple[str, str | None, tuple[str, ...]]]] = {
    Kind.DATE: [
        (
            r"\bappl|submi|\bfiled\b|\bdate\b|prepared|issued?\b|received|lodged",
            None,
            ("application_date",),
        ),
    ],
    Kind.AREA: [
        (
            r"\b(?:lot|property|parcel|site|land)\b(?: \w+){0,3}?"
            r" (?:is|has|covers|measures|contains)\b",
            r"floor|\bgfa\b|building|structure|roof|coverage",
            ("lot_sqft",),
        ),
        (r"cover|footprint|\broofed\b|take up", None, ("covered_sqft",)),
        (
            r"\b(?:lot|property|parcel|site|land)\b",
            r"floor|\bgfa\b|interior|living|building|structure",
            ("lot_sqft",),
        ),
        (rf"{HOUSE} ?(?:\+|and|&|plus)|(?:\+|and|&|plus) (?:the )?(?:main )?{HOUSE}",
         None, ("total_floor_sqft",)),
        (NEW, r"\bsite\b|\blot\b|\ball\b|combined|existing", ("cottage_sqft",)),
        (TOGETHER + r"|\bsite\b", None, ("total_floor_sqft",)),
        (r"floor|\bgfa\b|interior|living", None, ("cottage_sqft", "total_floor_sqft")),
        (
            r"\barea\b|\bsize\b|square footage",
            None,
            ("cottage_sqft", "total_floor_sqft", "covered_sqft"),
        ),
    ],
    Kind.LENGTH: [
        (rf"\b(?:street|front) {EDGE}\b", None, ("front_setback_ft",)),
        (rf"\b(?:rear|back) {EDGE}\b", None, ("rear_setback_ft",)),
        (
            r"\bgap\b|separat|\bapart\b|between (?:the )?(?:\w+ )?(?:building|structure|house|home)"
            rf"|\b(?:from|to) (?:the )?(?:main |existing |principal |primary )?{HOUSE}"
            rf"|{HOUSE} to (?:the )?(?:dadu|cottage|new|backyard)",
            None,
            ("building_gap_ft",),
        ),
        (r"\bstreet[ -]side\b", None, ("front_setback_ft",)),
        (rf"\bside\b.*{AVERAGE}|{AVERAGE}.*\bside\b", None, (SIDES[0],)),
        (rf"\bside\b.*{NARROWEST}|{NARROWEST}.*\bside\b", None, (SIDES[1],)),
        (r"\bside (?:yard|setback|lot|property|line|boundary)|setback.*\bside\b", None, SIDES),
        (
            r"height|\btall\b|\bhigh\b|\bridge\b|\bgrade\b|top of|above (?:the )?ground",
            None,
            ("height_ft",),
        ),
        (r"\bfront\b|\bstreet\b", r"\bwide\b|\bwidth\b", ("front_setback_ft",)),
        (r"\b(?:rear|back|behind)\b", r"\bwide\b|\bwidth\b", ("rear_setback_ft",)),
        (rf"\bsetbacks?\b|\byard\b|\b{EDGE}\b", None, SETBACKS),
    ],
    Kind.PITCH: [(r"roof|pitch|slope|\brise\b", None, ("roof_rise_per_12",))],
    Kind.COUNT: [
        (r"\bbed(?:s|rooms?)?\b|sleeping rooms?", None, ("bedrooms",)),
        (r"\badus?\b|\baccessory (?:units?|dwellings?)\b", None, ("adus",)),
        (
            r"\b(?:main|principal|primary|existing|single-family) "
            r"(?:dwelling units|homes?|houses?|dwellings?|residences?)\b",
            None,
            ("main_homes",),
        ),
    ],
    Kind.YES_NO: [(r"\balley\b", None, ("rear_on_alley",))],
}  # fmt: skip
ANOTHER_BUILDING = "This may be about another building."
ABOUT_THE_HOUSE = {"cottage_sqft", "height_ft", "roof_rise_per_12", "bedrooms", *SETBACKS}

# Words that show what is missing when a label has no value. "NEW DADU" alone is only a title.
NAMES_A_VALUE = {
    Kind.DATE: r"date|prepared|submitted|filed|issued|received|lodged",
    Kind.AREA: r"\barea\b|\bsize\b|floor|\bgfa\b|cover|footprint|\b(?:parcel|site|lot) (?:is|of)\b",
    Kind.LENGTH: r"height|\btall\b|\bhigh\b|setback|yard|distance|separat|between|apart|\btop of\b"
    r"|\b(?:line|boundary)\b",
    Kind.PITCH: r"pitch|slope|\brise\b",
    Kind.COUNT: r"number|count|\bno\. of|\btotal\b|\bbeds\b|bedrooms|units|houses|homes|residences",
    Kind.YES_NO: r"alley",
}
UNFINISHED = re.compile(
    rf"{BLANK}|[a-z] \.|[:=?]$|\b(?:to|is|are|be|on|of|a|covers|gives|measures|in all)[.:]?$",
    re.IGNORECASE,
)

A_LIMIT = re.compile(
    r"^\W*(?:max|min|maximum|minimum|allowed|required|limit|permitted)\b", re.IGNORECASE
)
# "Maximum height" alone is the rule. "Max. ridge height, new unit" describes the plan.
A_LIMIT_ALONE = re.compile(
    r"(?:max\.?|maximum) (?:building |structure )?height|(?:building )?height limit"
    r"|(?:.* )?(?:allowed|allowable|permitted) (?:\w+ )?height\b.*",
    re.IGNORECASE,
)
A_COMPARISON = re.compile(
    r"\b(?:than|past|over|under|at least|at most|up to|exceeds?|allowed|required|limit|code)$",
    re.IGNORECASE,
)
OTHER_COLUMN = re.compile(
    r"allowed|required|limit|code|m(?:ax|in)imum|existing|current|today", re.IGNORECASE
)

CASES = {
    "environmentally critical area": r"critical area|\beca\b|steep slope|wetland|landslide",
    "shoreline lot": r"shoreline",
    "protected tree": r"(?:protected|exceptional) tree|tree protection|\blarge \w+ that must stay",
    "conversion of an existing building": (
        r"\bconver(?:t|sion)|reuses|turning .*(?:garage|shed|workshop|building).* into"
        r"|(?:old|existing) (?:garage|shed|workshop|building).*(?:rebuilt|remodel)"
    ),
    "through lot": (
        r"through lot|streets? .*\bfront and (?:the )?(?:rear|back)|street at (?:each|both)"
    ),
    "frequent-transit exception": r"\btransit\b|\bfrequent (?:bus|train|service)",
    "stacked units": r"stacked|on top of|above another|upper unit .*lower unit",
    "shed or butterfly roof above 32 ft": r"(?:butterfly|shed|single-slope) roof.*\b32\b",
    "driveway or parking aisle between the buildings": (
        r"\b(?:driveway|aisle|cars) .*(?:between|separates)"
    ),
    "claim for the 42 ft height limit": (
        r"\b42[ -](?:ft|foot|feet)\b.*(?:height|allow|limit|max)"
        r"|(?:height|allow|limit|max).*\b42[ -](?:ft|foot|feet)\b"
    ),
}
NONE_APPLY = re.compile(
    r"\bnone\b|\bno (?:environmentally |known )?(?:critical|special|shoreline)", re.IGNORECASE
)

# Correct words that a typing mistake can make unreadable, such as "setabck".
KNOWN_WORDS = tuple(
    "accessory alley apart application average backyard bedroom bedrooms behind between building"
    " buildings combined cottage coverage covers distance dwelling existing filed floor footprint"
    " front gross height house houses interior least lot narrowest parcel pitch prepared primary"
    " principal property residences ridge separation setback side site slope street structures"
    " submitted tightest total".split()
)


def read_with_patterns(segments: list[Segment]) -> ReaderOutput:
    sentences = find_sentences(segments)
    clear: dict[str, list[Candidate]] = defaultdict(list)
    vague: list[tuple[Candidate, tuple[str, ...]]] = []
    doubtful: dict[str, list[Candidate]] = defaultdict(list)
    candidates = find_candidates(segments)
    for candidate in candidates:
        fields = fields_for(candidate)
        if is_about_another_building(candidate, fields):
            for field in fields:
                doubtful[field].append(candidate)
        elif len(fields) == 1:
            clear[fields[0]].append(candidate)
        elif fields:
            vague.append((candidate, fields))
    # A vague label can only be a field that is not given clearly somewhere else.
    unclear: dict[str, list[tuple[Candidate, list[str]]]] = defaultdict(list)
    for candidate, fields in vague:
        could_be = [field for field in fields if field not in clear]
        for field in could_be:
            unclear[field].append((candidate, could_be))
    unreadable = _labels_without_a_value(sentences, candidates)
    return ReaderOutput(
        fields={
            field: _predict(
                clear[field], unclear[field], unreadable.get(field), doubtful.get(field, [])
            )
            for field in FIELDS
        },
        special_cases=_special_cases(sentences),
    )


def fields_for(candidate: Candidate) -> tuple[str, ...]:
    """The fields that a value can belong to. An empty result means that it is not an answer."""
    if is_limit(candidate) or is_a_detail(candidate):
        return ()
    if candidate.label:
        return _match(candidate.kind, _tidy(candidate.label))
    # Read the words beside the value first, and the whole sentence only if they do not help.
    nearby = _tidy(f"{candidate.before} {candidate.after}")
    if re.search(OTHER_THINGS, nearby) and not re.search(TOGETHER, nearby):
        return ()
    fields = _match(candidate.kind, nearby)
    # "The main house has 3 bedrooms and is 20 ft tall": both values describe the house.
    about_house = re.match(HOUSE_FIRST, _tidy(candidate.sentence)) and not re.search(NEW, nearby)
    if about_house and ABOUT_THE_HOUSE.intersection(fields):
        return ()
    if len(fields) == 1 or candidate.kind == Kind.COUNT:
        return fields
    return _match(candidate.kind, _tidy(candidate.sentence)) or fields


def is_about_another_building(candidate: Candidate, fields: tuple[str, ...]) -> bool:
    """Is this about a neighbor, or about the building that is there today?

    Such a value is never the answer. It is only shown for a person to judge, when nothing better is
    found.
    """
    if not ABOUT_A_PROPERTY.intersection(fields):
        return False
    sentence = _tidy(candidate.sentence)
    words = _tidy(candidate.label or f"{candidate.before} {candidate.after}")
    if not candidate.label and not _match(candidate.kind, words):
        words = sentence  # the words beside the value do not say what it is
    if re.search(NEIGHBOR, words):
        return True
    # "Ours and the neighbor's are 17 ft and 30 ft tall" does not say which value is ours.
    several = len(PATTERN.findall(sentence)) > 1
    if several and re.search(NEIGHBOR, sentence) and not re.search(NEW, words):
        return True
    is_main = re.search(EXISTING, words) and not re.search(NEW, words)
    return bool(is_main and ABOUT_THE_HOUSE.intersection(fields))


def is_limit(candidate: Candidate) -> bool:
    """Is this what the rules allow, or what is there today, and not what is planned?"""
    return bool(
        OTHER_COLUMN.search(candidate.column)
        or A_LIMIT.search(candidate.after)
        or A_COMPARISON.search(candidate.before)
        or _is_limit_alone(candidate)
    )


def _is_limit_alone(candidate: Candidate) -> bool:
    words = (candidate.label or candidate.before).strip(" .:=")
    return bool(A_LIMIT_ALONE.fullmatch(words))


def _match(kind: Kind, words: str) -> tuple[str, ...]:
    if re.search(OTHER_THINGS, words) and not re.search(TOGETHER, words):
        return ()
    for needed, forbidden, fields in RULES[kind]:
        if re.search(needed, words) and not (forbidden and re.search(forbidden, words)):
            about_house = re.search(HOUSE, words) and not re.search(NEW, words)
            return () if about_house and ABOUT_THE_HOUSE.intersection(fields) else fields
    return ()


def _tidy(words: str) -> str:
    """Lower case, with small spelling mistakes corrected. The evidence keeps the original."""
    return re.sub(r"[a-z]{4,}", lambda match: _correct(match.group()), words.lower())


def _correct(word: str) -> str:
    """Two neighbouring letters may have changed places."""
    if word in KNOWN_WORDS:
        return word
    for known in KNOWN_WORDS:
        if len(known) == len(word) and sorted(known) == sorted(word):
            wrong = [i for i, (a, b) in enumerate(zip(word, known, strict=True)) if a != b]
            if len(wrong) == 2 and wrong[1] == wrong[0] + 1:
                return known
    return word


def _predict(
    clear: list[Candidate],
    unclear: list[tuple[Candidate, list[str]]],
    unreadable: str | None,
    doubtful: Sequence[Candidate] = (),
) -> FieldPrediction:
    if clear:
        return _from_clear(clear)
    if unclear:
        return FieldPrediction(
            status=Status.AMBIGUOUS,
            reading=Reading(
                state=State.AMBIGUOUS,
                mentions=[_mention(candidate, could_be) for candidate, could_be in unclear],
            ),
            snippets=[_snippet(candidate) for candidate, _ in unclear],
            reason="The label does not say which field this is.",
        )
    if unreadable:
        return FieldPrediction(
            status=Status.UNSUPPORTED,
            reason=f"The label is there, but no value could be read beside it: {unreadable}",
        )
    if doubtful:
        return FieldPrediction(
            status=Status.AMBIGUOUS,
            reading=Reading(state=State.AMBIGUOUS, mentions=[_mention(c) for c in doubtful]),
            snippets=[_snippet(candidate) for candidate in doubtful],
            reason=ANOTHER_BUILDING,
        )
    return FieldPrediction(status=Status.NOT_FOUND, reading=Reading(state=State.ABSENT))


def _from_clear(clear: list[Candidate]) -> FieldPrediction:
    first = clear[0].converted
    values = {(c.converted.value, c.converted.low, c.converted.high) for c in clear}
    if len(values) > 1:
        state, reason = State.CONFLICTING, "The document gives different values."
        if len({str(c.converted.value) for c in clear}) < 2:  # two different ranges
            state = State.AMBIGUOUS
        reading = Reading(state=state, mentions=[_mention(c) for c in clear])
    else:
        reason = None
        if first.low is not None:
            state = State.RANGE
        elif all(c.converted.approximate for c in clear):
            state = State.APPROXIMATE
        else:
            state = State.STATED
        reading = Reading(
            state=state,
            value=first.value,
            low=first.low,
            high=first.high,
            mentions=[_mention(c) for c in clear],
        )
    return FieldPrediction(
        status=STATUS_OF[state],
        reading=reading,
        snippets=[_snippet(candidate) for candidate in clear],
        reason=reason,
    )


def _mention(candidate: Candidate, could_be: list[str] | None = None) -> Mention:
    return Mention(
        text=candidate.text,
        page=candidate.page,
        boxes=[candidate.box],
        could_be=could_be or [],
        **candidate.converted.model_dump(),
    )


def _snippet(candidate: Candidate) -> str:
    if candidate.label:
        return f"{candidate.label} | {candidate.sentence}"
    return candidate.sentence


def _labels_without_a_value(
    sentences: list[Sentence], candidates: list[Candidate]
) -> dict[str, str]:
    """Labels and sentences that name a field but give no value, by field.

    This only matters for a field that is not found anywhere else.
    """
    answered = {
        words
        for c in candidates
        if not is_limit(c) or _is_limit_alone(c)
        for words in (c.sentence, c.label)
        if words
    }
    found: dict[str, str] = {}
    for sentence in sentences:
        text = sentence.text.strip()
        is_label = len(text.split()) <= 8 and text[-1] not in ".!"
        if sentence.text in answered or not (is_label or UNFINISHED.search(text)):
            continue
        words = _tidy(text)
        for kind, names in NAMES_A_VALUE.items():
            fields = _match(kind, words) if re.search(names, words) else ()
            if len(fields) == 1:
                found.setdefault(fields[0], text)
    return found


def _special_cases(sentences: list[Sentence]) -> CasesPrediction:
    mentions, none_apply = [], []
    for sentence in sentences:
        first = sentence.first
        place: dict[str, Any] = {"text": sentence.text, "page": first.page, "boxes": [first.box()]}
        if NONE_APPLY.search(sentence.text):
            none_apply.append(CaseMention(case=None, **place))
            continue
        for case, words in CASES.items():
            if re.search(words, sentence.text, re.IGNORECASE):
                mentions.append(CaseMention(case=case, **place))
    if mentions and none_apply:
        return CasesPrediction(
            status=Status.AMBIGUOUS,
            mentions=mentions + none_apply,
            reason="The document names a special case, and also says that none apply.",
        )
    if mentions or none_apply:
        value = sorted({mention.case for mention in mentions if mention.case})
        return CasesPrediction(status=Status.FOUND, value=value, mentions=mentions + none_apply)
    return CasesPrediction(status=Status.NOT_FOUND)


def read_pdf(data: bytes) -> Prediction:
    return read_plan(data, read_with_patterns, NAME)
