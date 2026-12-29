"""Find every value in a PDF that could be an answer, with the words that explain it.

A reader then decides which field each candidate belongs to, or that it is not an answer.
"""

import re
from collections import defaultdict
from dataclasses import dataclass, field
from itertools import pairwise

from .pdf_text import Rows as AllRows
from .pdf_text import Segment
from .plan_schema import MIXED_NUMBER, NUMBER, UNITS, Box, CannotConvert, Converted, Kind, convert

FAR = 40  # times the height of the text
BLANK = "▯"  # stands for a gap in a sentence, where something cannot be read

ABOUT = r"(?:(?:about|approx\.?|approximately|roughly|around) |~ ?)?"
PLUS_MINUS = r"(?: ?±)?"
TO = r"(?: to | ?– ?)"
AREA_UNIT = f"(?:{UNITS['sq ft']}|{UNITS['acre']})"
INCHES = rf"(?:{MIXED_NUMBER}) ?{UNITS['in']}(?![a-z])"
# 19'-5 without the mark for inches has lost a part, such as a fraction that is drawn separately.
# Reading only the 19' would be wrong.
LOST_INCHES = r"(?! ?- ?\d)"
ONE_LENGTH = rf"(?:(?:{NUMBER}) ?{UNITS['ft']}(?![a-z])(?:[ -]*{INCHES}|{LOST_INCHES})|{INCHES})"
MONTH = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?"
START = r"(?<![\w.,#$/-])"
# The scale of a drawing, such as 1/4" = 1'-0" or 1" = 10'. It is not a measurement of anything.
SCALE = r"(?:\d+ )?(?:\d+/)?\d+ ?[\"”″] ?= ?\d+ ?['’′](?: ?- ?\d+ ?[\"”″])?"

# The first pattern that matches at a place wins, so the order matters.
PATTERN = re.compile(
    "|".join(
        [
            rf"(?P<date>\b{MONTH} \d{{1,2}}, \d{{4}}\b|\b\d{{1,2}} {MONTH} \d{{4}}\b"
            r"|\b\d{1,2}/\d{1,2}/\d{4}\b|\b\d{4}-\d{2}-\d{2}\b)",
            rf"(?P<pitch>{START}\d{{1,2}}(?:\.\d+)?(?: ?[:/] ?| in )12\b(?! ?(?:sq|ft|feet)))",
            rf"(?P<scale>{SCALE})",
            # Phone numbers, fractions, parcel numbers, "2nd" and percentages are not answers.
            r"(?P<skip>\(\d{3}\) ?\d{3}-\d+|\d+/\d+|\d+-\d{3,}|\d+(?:st|nd|rd|th|%)\b)",
            rf"(?P<area>{START}{ABOUT}(?:(?:{NUMBER})(?: ?{AREA_UNIT})?{TO})?"
            rf"(?:{NUMBER}) ?{AREA_UNIT}(?![\w²]){PLUS_MINUS})",
            rf"(?P<length>{START}{ABOUT}(?:(?:{ONE_LENGTH}|{NUMBER}){TO})?"
            rf"{ONE_LENGTH}(?!²){PLUS_MINUS})",
            rf"(?P<other>{START}(?:{NUMBER})[- ]?(?:amps?|foot|%)\b)",
            r"(?P<count>(?<![\w.,#$/'-])\d{1,2}(?![\w'\"]|[.,/:-]\d))",
            r"(?P<yes_no>\b(?:yes|no|y|n)\b(?=\.?$))",
        ]
    ),
    re.IGNORECASE,
)
KINDS = {
    "date": Kind.DATE,
    "pitch": Kind.PITCH,
    "area": Kind.AREA,
    "length": Kind.LENGTH,
    "count": Kind.COUNT,
    "yes_no": Kind.YES_NO,
}

ABBREVIATION = re.compile(r"\b(?:avg|min|max|incl|approx|bldg|ext|prop|exist)\.$", re.IGNORECASE)
LIST_NUMBER = re.compile(r"[A-Z]?\d{1,2}[.)]?|[-•]")  # a cell that numbers a note, such as "N3"
LIST_START = re.compile(r"^(?:\d{1,2}[.)]|[A-Z]\d{1,2}[.)]?|[-•]) ?(?=[A-Z])")
ENDS_WITH_VALUE = re.compile(
    r"(?:\d|['\"²±]|\b(?:yes|no|y|n|sf|ft|in|feet|inches|acres?))\.?$", re.IGNORECASE
)
COLUMN_TITLE = re.compile(
    r"(?:item|proposed|allowed|required|limit|code|maximum|minimum|existing|current"
    r"|(?:house |existing |as built )?today)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Candidate:
    kind: Kind
    text: str
    converted: Converted
    page: int
    box: Box
    sentence: str
    before: str  # the words between the previous value in the sentence and this one
    after: str  # the words between this value and the next one
    label: str  # the words above, below or beside a value that stands alone
    column: str  # the title of the table column, if there is one


@dataclass
class Block:
    """The lines of one paragraph, or one label. None is a gap inside a line."""

    parts: list[Segment | None] = field(default_factory=list)

    @property
    def text(self) -> str:
        return " ".join(part.text if part else BLANK for part in self.parts)

    def place(self, start: int, end: int) -> tuple[Segment, int, int]:
        """The segment with this text, and where the text is inside it."""
        for part in self.parts:
            size = len(part.text) if part else 1
            if part and start < size:
                return part, start, min(end, size)
            start, end = start - size - 1, end - size - 1
        raise IndexError(start)


@dataclass(frozen=True)
class Sentence:
    text: str
    start: int  # where it begins in the block
    block: Block

    @property
    def first(self) -> Segment:
        return self.block.place(self.start, self.start + 1)[0]


class Rows(AllRows):
    """The segments by height, and the column titles of each page."""

    def __init__(self, segments: list[Segment]):
        super().__init__(segments)
        self._titles: dict[tuple[int, int], list[Segment]] = defaultdict(list)
        for segment in segments:
            if COLUMN_TITLE.fullmatch(segment.text):
                self._titles[segment.side].append(segment)

    def titles(self, segment: Segment) -> list[Segment]:
        return self._titles.get(segment.side, [])


def find_sentences(segments: list[Segment]) -> list[Sentence]:
    """Every sentence and every label."""
    found = []
    for block in _blocks(segments):
        text = block.text
        numbered = LIST_START.match(text)
        start = numbered.end() if numbered else 0
        for space in re.finditer(r"(?<=[.!?]) (?=[A-Z])", text):
            if _is_sentence_end(text[start : space.start()], text[space.end() :]):
                found.append(Sentence(text[start : space.start()], start, block))
                start = space.end()
        found.append(Sentence(text[start:], start, block))
    return [sentence for sentence in found if sentence.text.strip(f". {BLANK}")]


def _is_sentence_end(before: str, after: str) -> bool:
    if before.endswith(".."):
        return False  # a row of dots leads to the value
    if before.endswith("?"):
        return not re.match(r"(?:yes|no|y|n)\b", after, re.IGNORECASE)
    if re.search(r"\bno\.$", before, re.IGNORECASE):
        return not re.match(r"of\b", after, re.IGNORECASE)  # "NO. OF BEDROOMS"
    return not ABBREVIATION.search(before)


def find_candidates(segments: list[Segment], centered_labels: bool = True) -> list[Candidate]:
    """centered_labels also finds labels that line up with the middle or the right of a value, as
    on a drawing. The trained model never saw those, so it is used without them."""
    found = []
    rows = Rows(segments)
    for sentence in find_sentences(segments):
        text = sentence.text
        values = []
        for match in PATTERN.finditer(text):
            kind = KINDS.get(match.lastgroup or "")
            words = _without_period(match.group())
            if kind:
                try:
                    values.append((match.start(), kind, words, convert(kind, words)))
                except CannotConvert:
                    continue  # such as February 30
        between = _split_between([(at, at + len(words)) for at, _, words, _ in values], text)
        for index, (at, kind, words, converted) in enumerate(values):
            start = sentence.start + at
            segment, left, right = sentence.block.place(start, start + len(words))
            found.append(
                Candidate(
                    kind=kind,
                    text=words,
                    converted=converted,
                    page=segment.page,
                    box=segment.box(left, right),
                    sentence=text,
                    before=between[index][0],
                    after=between[index][1],
                    label="" if has_words(text) else _label_for(segment, rows, centered_labels),
                    column=_column(segment, left, rows),
                )
            )
    return found


def _without_period(text: str) -> str:
    """Leave out a period that ends the sentence, as in "The lot is 0.1 acre."."""
    if text.endswith(".") and not re.search(r"sq\.? ?ft\.$", text, re.IGNORECASE):
        return text[:-1]
    return text


def _split_between(places: list[tuple[int, int]], text: str) -> list[tuple[str, str]]:
    """The words before and after each value.

    "5 ft at the front, 3 ft at the side": the words before the comma belong to the first value.
    """
    before, after = [text[: places[0][0]]] if places else [], []
    for (_, end), (start, _) in pairwise(places):
        words = text[end:start]
        comma = re.search(r"[,;]| and ", words)
        after.append(words[: comma.start()] if comma else words)
        before.append(words[comma.end() :] if comma else words)
    if places:
        after.append(text[places[-1][1] :])
    return [(b.strip(), a.strip()) for b, a in zip(before, after, strict=True)]


def has_words(text: str) -> bool:
    """Is there a word that could explain a value? Units and limits do not."""
    words = re.findall(r"[A-Za-z]{2,}", PATTERN.sub(" ", text))
    return any(word.lower() not in {"max", "min", "maximum", "minimum", "na"} for word in words)


def _blocks(segments: list[Segment]) -> list[Block]:
    """Join the lines of a paragraph, because a sentence can continue on the next line."""
    on_the_left: set[int] = set()  # segments with another one to the right, as in a table
    on_the_right: set[int] = set()
    rows = Rows(segments)
    for index, one in enumerate(segments):
        for later, other in rows.near(one):
            if later > index and one.same_row(other) and not _in_one_sentence(one, other):
                left, right = sorted((one, other), key=lambda segment: segment.left)
                if not LIST_NUMBER.fullmatch(left.text):
                    on_the_left.add(id(left))
                    on_the_right.add(id(right))
    found: list[Block] = []
    previous: Segment | None = None
    for segment in segments:
        if previous and _in_one_sentence(previous, segment):
            found[-1].parts += [None, segment]
        elif (
            previous
            and id(previous) not in on_the_left
            and id(segment) not in on_the_left | on_the_right
            and _next_line(found[-1], previous, segment)
        ):
            found[-1].parts.append(segment)
        else:
            found.append(Block([segment]))
        previous = segment
    return [block for block in found if not _only_numbers_a_note(block, rows)]


def _in_one_sentence(one: Segment, other: Segment) -> bool:
    """Is there only a gap between them, such as a smudge over a value?"""
    return (
        one.same_row(other)
        and 0 < other.left - one.right < 8 * one.height
        and bool(re.match(r"[.,;]|[a-z]+ [a-z]|[a-z]+\.", other.text))
        and has_words(one.text)
    )


def _next_line(block: Block, previous: Segment, segment: Segment) -> bool:
    first = next(part for part in block.parts if part)
    gap = previous.bottom - segment.top
    return (
        previous.side == segment.side
        and abs(first.left - segment.left) < 3
        and abs(previous.height - segment.height) < 1
        and -2 < gap < segment.height * 0.75
        # A short line is a label or the end of a paragraph.
        and previous.right - first.left > 14 * previous.height
        # "LOT SIZE = 5,000 SF" is complete, and the next line is another label.
        and not (ENDS_WITH_VALUE.search(previous.text) and segment.text[0].isupper())
        and not previous.text.endswith(".")
        # After "Main houses:" a line with a capital letter starts something new.
        and (
            previous.text[-1] not in ":?="
            or bool(re.match(r"[\da-z]|(?:Yes|No|YES|NO|Y|N)\b", segment.text))
        )
    )


def _only_numbers_a_note(block: Block, rows: Rows) -> bool:
    """Is this the number of a note, such as "3." with a sentence beside it?"""
    segment = block.parts[0]
    if len(block.parts) > 1 or segment is None or not LIST_NUMBER.fullmatch(segment.text):
        return False
    return any(
        segment.same_row(other) and 0 < other.left - segment.right < 30 and has_words(other.text)
        for _, other in rows.near(segment)
    )


def _column(segment: Segment, start: int, rows: Rows) -> str:
    left = segment.edges[start][0]
    titles = [
        other
        for other in rows.titles(segment)
        if other.bottom > segment.top - 3 and abs(other.left - left) < 5
    ]
    return min(titles, key=lambda title: title.bottom).text if titles else ""


def label_for(segment: Segment, segments: list[Segment]) -> str:
    """The label just above or below in the same column, and otherwise to the left in the row."""
    return _label_for(segment, Rows(segments), centered=False)


def _label_for(segment: Segment, rows: Rows, centered: bool) -> str:
    around = [
        other
        for _, other in rows.near(segment, 1.4 * segment.height)
        if has_words(other.text)
        and not COLUMN_TITLE.fullmatch(other.text)
        and not ENDS_WITH_VALUE.search(other.text)  # a label that already has its value
    ]
    left = [
        other for other in around if other.same_row(segment) and other.right <= segment.left + 1
    ]
    if left and _column(segment, 0, rows):
        return min(left, key=lambda other: other.left).text  # the first cell of a table row
    near = []
    for other in around:
        below = other.top < segment.top
        distance = max(other.bottom - segment.top, segment.bottom - other.top)
        if _lined_up(other, segment, centered) and -3 < distance < 1.4 * segment.height:
            # In a tight list of labels and values, a label above fits better than one below.
            near.append((distance + (0.3 * segment.height if below else 0), other.text))
    if near:
        return min(near)[1]
    if not left:
        return ""
    # On a large sheet, words far to the left belong to another drawing.
    nearest = max(left, key=lambda other: other.right)
    return nearest.text if segment.left - nearest.right < FAR * segment.height else ""


def _lined_up(label: Segment, value: Segment, centered: bool) -> bool:
    most = 0.6 * value.height if centered else 0
    return (
        abs(label.left - value.left) < 4
        or abs(label.right - value.right) < most
        or abs(label.left + label.right - value.left - value.right) / 2 < most
    )
