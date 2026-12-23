"""Find every value in a PDF that could be an answer, with the words that explain it.

A reader then decides which fact each candidate belongs to, or that it is not an answer.
"""

import re
from dataclasses import dataclass
from datetime import datetime
from itertools import pairwise

from .pdf_text import Segment

NUMBER = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?"
DATES = {
    r"[A-Z][a-z]{2,8}\.? \d{1,2}, \d{4}": ("%B %d, %Y", "%b %d, %Y", "%b. %d, %Y"),
    r"\d{1,2}/\d{1,2}/\d{4}": ("%m/%d/%Y",),
    r"\d{4}-\d{2}-\d{2}": ("%Y-%m-%d",),
}
# The first pattern that matches at a place wins, so the order matters.
PATTERN = re.compile(
    "|".join(
        [
            rf"(?P<date>\b(?:{'|'.join(DATES)})\b)",
            r"(?P<pitch>\b(?P<rise>\d{1,2}(?:\.\d+)?)(?: ?[:/] ?| in )12\b(?!/| ?(?:sq|ft|feet)))",
            r"(?P<skip>^\d{1,2}\.(?= )|\(\d{3}\) ?\d{3}-\d+|\d+/\d+|\d+-\d{3,}|\d+(?:st|nd|rd|th|TH|%))",
            rf"(?P<area>(?P<size>{NUMBER}) ?(?:sq\.? ?ft\.?|square feet|SF\b|sf\b|ft²|ft2))",
            rf"(?P<length>(?P<feet>{NUMBER})(?:'|[ -]?(?:feet|foot|ft)\b)"
            r"(?:[ -]*(?P<inches>\d+(?:\.\d+)?) ?(?:\"|in\b))?)",
            rf"(?P<other>(?:{NUMBER}) ?(?:\"|inch(?:es)?\b|amps?\b))",
            r"(?P<count>(?<![\w.,#$])\d{1,2}(?![\d'\"]|[.,/:-]\d))",
            r"(?P<alley>^(?:(?P<no_alley>.*\bno alley)|alley)$)",  # a drawing names the alley itself
            r"(?P<yes_no>\b(?:Yes|No|YES|NO|Y|N)\b(?=\.?$|\. [A-Z\d]))",
        ]
    )
)
# An abbreviation is not the end of a sentence.
SENTENCE_END = re.compile(r"(?<=[.!])(?<!\bNo\.)(?<!\b[A-Z][a-z]{2}\.)\s+(?=[A-Z]|\d{1,2}\. )")


@dataclass(frozen=True)
class Candidate:
    kind: str  # date, pitch, area, length, count or yes_no
    value: str  # in feet, square feet or inches of rise, written as a plain number
    text: str
    page: int
    sentence: str
    before: str  # the words between the previous value in the sentence and this one
    after: str  # the words between this value and the next one
    label: str  # the words beside or above it, when it stands alone
    segment: Segment


def find_candidates(segments: list[Segment]) -> list[Candidate]:
    found = []
    for block in _blocks(segments):
        text = " ".join(segment.text for segment in block)
        start = 0
        for sentence in SENTENCE_END.split(text):
            start = text.index(sentence, start)
            matches = [(match, _value(match)) for match in PATTERN.finditer(sentence)]
            matches = [(match, value) for match, value in matches if value is not None]
            for index, (match, value) in enumerate(matches):
                previous_end = matches[index - 1][0].end() if index else 0
                next_start = (
                    matches[index + 1][0].start() if index + 1 < len(matches) else len(sentence)
                )
                segment = _segment_at(block, start + match.start())
                alone = len(re.findall(r"[A-Za-z]{2,}", PATTERN.sub("", sentence))) < 2
                found.append(
                    Candidate(
                        kind=_kind(match),
                        value=value,
                        text=match.group(),
                        page=segment.page,
                        sentence=sentence,
                        before=sentence[previous_end : match.start()].strip(),
                        after=sentence[match.end() : next_start].strip(),
                        label=_label(segment, segments) if alone else "",
                        segment=segment,
                    )
                )
    return found


KINDS = ("date", "pitch", "area", "length", "count", "yes_no")


def _kind(match: re.Match) -> str:
    return next(kind for kind in KINDS if match.group(kind))


def _value(match: re.Match) -> str | None:
    if match.group("date"):
        for pattern, formats in DATES.items():
            if re.fullmatch(pattern, match.group()):
                for form in formats:
                    try:
                        return str(datetime.strptime(match.group(), form).date())
                    except ValueError:
                        continue
        return None
    if match.group("pitch"):
        return match.group("rise")
    if match.group("area"):
        return match.group("size").replace(",", "")
    if match.group("length"):
        feet = float(match.group("feet").replace(",", ""))
        return f"{feet + float(match.group('inches') or 0) / 12:.4f}".rstrip("0").rstrip(".")
    if match.group("count"):
        return match.group()
    if match.group("yes_no"):
        return "yes" if match.group()[0] == "Y" else "no"
    return None


def _segment_at(block: list[Segment], position: int) -> Segment:
    for segment in block:
        if position < len(segment.text) + 1:
            return segment
        position -= len(segment.text) + 1
    return block[-1]


def _blocks(segments: list[Segment]) -> list[list[Segment]]:
    """Join the lines of a paragraph, because a sentence can continue on the next line."""

    def has_right_neighbor(segment):
        return any(segment.same_row(o) and o.left > segment.right for o in segments)

    blocks = [[segments[0]]] if segments else []
    for previous, segment in pairwise(segments):
        gap = previous.bottom - segment.top
        continues = (
            previous.page == segment.page
            and not re.match(r"\d{1,2}\. ", segment.text)  # a new item in a numbered list
            and not (_ends_with_answer(previous.text) and segment.text[0].isupper())
            and abs(previous.left - segment.left) < 3
            and abs(previous.height - segment.height) < 1
            and -1 < gap < segment.height
            and not has_right_neighbor(previous)
            and not has_right_neighbor(segment)
        )
        if continues:
            blocks[-1].append(segment)
        else:
            blocks.append([segment])
    return blocks


def _ends_with_answer(line: str) -> bool:
    """Is this a line of a list, such as "Lot size: 5,000 sq ft"?"""
    return any(
        match.end() == len(line) and re.search(r"[:=] ?$", line[: match.start()])
        for match in PATTERN.finditer(line)
    )


def _label(segment: Segment, segments: list[Segment]) -> str:
    """Look to the left on the same row, and then above in the same column."""

    def has_words(other):
        return bool(re.search(r"[A-Za-z]{3,}", PATTERN.sub("", other.text)))

    left = [o for o in segments if o.same_row(segment) and o.right <= segment.left + 1]
    left = [o for o in left if has_words(o) and segment.left - o.right < 40 * segment.height]
    above = [
        o
        for o in segments
        if o.page == segment.page
        and has_words(o)
        and 0 <= o.bottom - segment.top + 3 < 3 * segment.height
        and o.left < segment.right
        and o.right > segment.left
    ]
    # A label just above, starting at the same place, is stronger than one far to the left.
    aligned = [o for o in above if abs(o.left - segment.left) < 3]
    near_left = [o for o in left if segment.left - o.right < 2 * segment.height]
    for options, distance in (
        (near_left, lambda o: segment.left - o.right),
        (aligned, lambda o: o.bottom - segment.top),
        (left, lambda o: segment.left - o.right),
        (above, lambda o: o.bottom - segment.top),
    ):
        if options:
            return min(options, key=distance).text
    return ""
