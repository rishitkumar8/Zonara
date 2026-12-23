"""The page layouts. Each family belongs to exactly one split.

The final test uses three other families, which scripts/make_pdfs.py draws: form, letter, drawings.
"""

import random

from reportlab.lib.pagesizes import legal, letter

from zonara.plan_schema import FIELDS, Kind

from .drawing import Sheet
from .facts import Item, Project, distraction, person
from .wording import Wording

FAMILIES = {
    "train": ("cards", "compare", "notes", "email", "sheet"),
    "validation": ("leaders", "memo"),
    "practice": ("matrix", "interview"),
}
TEST_FAMILIES = ("form", "letter", "drawings")

PLAN_SHEET = (1224, 792)  # 17 by 11 inches
FONTS = ("Helvetica", "Helvetica", "Times-Roman", "Courier", "Vera")


def page_size(layout: str, rng: random.Random):
    return PLAN_SHEET if layout == "sheet" else rng.choice([letter, letter, letter, legal])


class Layout:
    def __init__(self, sheet: Sheet, project: Project, wording: Wording, rng: random.Random):
        self.sheet, self.project, self.wording, self.rng = sheet, project, wording, rng
        self.person = person(rng)
        self.title = rng.choice(wording.titles)
        self.small = rng.choice([8, 8.5, 9])
        self.header, self.numbered = rng.random() < 0.5, rng.random() < 0.5
        if self.header:
            sheet.top -= 16
            sheet.y = sheet.top
        sheet.decorate = self.decorate

    def draw(self, layout: str) -> None:
        self.decorate()
        if self.rng.random() < 0.25:
            self.cover()
        getattr(self, f"draw_{layout}")()
        self.closing()
        self.sheet.save()

    # Parts that every layout can have

    def decorate(self) -> None:
        sheet = self.sheet
        width, height = sheet.size
        sheet.text(40, 20, self.wording.notice, 6.5)
        if self.numbered:
            sheet.text(width - 80, 20, f"Page {sheet.page}", 7)
        if self.header:
            sheet.text(40, height - 28, self.person["firm"], 7.5)
            sheet.text(width - 240, height - 28, self.person["address"], 7.5)

    def heading(self, words: str | None = None, size=None) -> None:
        size = size or self.rng.choice([13, 15, 18])
        self.sheet.need(size * 3)
        self.sheet.y -= size
        self.sheet.text(self.sheet.margin, self.sheet.y, words or self.title, size, bold=True)
        self.sheet.y -= size * 1.4

    def lines(self, sentences, size=None) -> None:
        for sentence in sentences:
            parts = [sentence] if isinstance(sentence, str) else sentence
            x = self.sheet.margin
            width = min(self.sheet.size[0] - x - 48, 320 if self.sheet.size == PLAN_SHEET else 540)
            self.sheet.paragraph(x, parts, width, size or self.small)
            self.sheet.y -= 4

    def cover(self) -> None:
        sheet = self.sheet
        sheet.y -= self.rng.randint(60, 200)
        self.heading(size=22)
        self.lines([self.applicant(), f"{self.person['firm']}"], 11)
        self.lines([self.distraction()], 10)
        sheet.next_page()

    def applicant(self) -> str:
        return self.wording.applicant.format(**self.person)

    def closing(self) -> None:
        """Special cases, values given again, and numbers that mean something else."""
        self.lines([[(case, case.text)] for case in self.project.cases])
        if self.project.repeats:
            if self.rng.random() < 0.5:
                self.sheet.next_page()
            self.lines([self.rng.choice(self.wording.recap)], self.small + 1)
            self.lines([sentence(item) for item in self.project.repeats])
        self.lines([self.distraction() for _ in range(self.rng.randint(0, 3))])

    def distraction(self) -> str:
        return distraction(self.rng, self.wording)

    # Training: labels above, below or beside values, in cards.
    def draw_cards(self) -> None:
        sheet, rng = self.sheet, self.rng
        columns, style = rng.choice([2, 3, 4]), rng.choice(["above", "above", "below", "boxed"])
        self.heading()
        self.lines([self.applicant()])
        step, height = (sheet.size[0] - 96) / columns, rng.choice([40, 46, 52])
        big = rng.choice([10, 11, 12])
        for start in range(0, len(self.project.items), columns):
            sheet.need(height + 6)
            for index, item in enumerate(self.project.items[start : start + columns]):
                x, y = sheet.margin + index * step + 4, sheet.y - 12
                label, value = (y - 16, y) if style == "below" else (y, y - 16)
                sheet.fit(x, label, item.label, step - 12, 8)
                sheet.fit(x, value, value_of(item), step - 12, big, bold=rng.random() < 0.3)
                if style == "boxed":
                    sheet.pdf.rect(x - 4, sheet.y - height + 2, step - 2, height - 4)
            sheet.y -= height
        sheet.y -= 12

    # Training: a table with other columns beside the proposed value.
    def draw_compare(self) -> None:
        sheet, rng = self.sheet, self.rng
        self.heading()
        columns = ["Allowed", "Proposed"] + ["House today"] * (rng.random() < 0.4)
        rng.shuffle(columns)
        style, row = rng.choice(["lines", "grid", "stripes", "plain"]), rng.choice([17, 20, 24])
        places = [sheet.margin + 240 + index * 100 for index in range(len(columns))]
        right = sheet.size[0] - sheet.margin

        def draw_head():
            for x, title in zip([sheet.margin, *places], ["Item", *columns], strict=True):
                sheet.text(x + 3, sheet.y - row + 6, title, 9.5, bold=True)
            sheet.y -= row

        draw_head()
        for number, item in enumerate(self.project.items):
            if sheet.y - row < sheet.bottom:
                sheet.next_page()
                draw_head()
            low = sheet.y - row
            if style == "stripes" and number % 2:
                sheet.pdf.setFillGray(0.92)
                sheet.pdf.rect(sheet.margin, low, right - sheet.margin, row, stroke=0, fill=1)
                sheet.pdf.setFillGray(0)
            sheet.fit(sheet.margin + 3, low + 6, item.label, 228, 9.5)
            for x, column in zip(places, columns, strict=True):
                parts = value_of(item) if column == "Proposed" else self.other(item, column)
                sheet.fit(x + 3, low + 6, parts, 92, 9.5)
            if style in ("lines", "grid"):
                sheet.pdf.line(sheet.margin, low, right, low)
            if style == "grid":
                for x in [sheet.margin, *places, right]:
                    sheet.pdf.line(x, low, x, low + row)
            sheet.y -= row
        sheet.y -= 14

    def other(self, item: Item, column: str) -> str:
        """An invented number beside the proposed one. It is not a real limit."""
        rng, kind = self.rng, FIELDS[item.field].kind if item.field else None
        end = rng.choice([" max", " min"]) if column == "Allowed" else ""
        if kind == Kind.LENGTH:
            return f"{rng.randint(3, 40)}'{end}"
        if kind == Kind.AREA:
            return f"{rng.randint(5, 50) * 100:,} SF{end}"
        if kind == Kind.COUNT:
            return f"{rng.randint(1, 4)}{end}"
        return rng.choice(["-", "n/a", ""])

    # Training: numbered, lettered or bulleted notes.
    def draw_notes(self) -> None:
        sheet, rng = self.sheet, self.rng
        self.heading()
        lines = [sentence(item) for item in self.project.items]
        for _ in range(rng.randint(2, 6)):
            lines.insert(rng.randrange(len(lines) + 1), [self.distraction()])
        style = rng.choice(["{n}.", "{n})", "-", "N{n}"])
        size, indent = rng.choice([8.5, 9, 10]), rng.choice([20, 26])
        for number, parts in enumerate(lines, 1):
            sheet.need(size * 3)
            sheet.text(sheet.margin, sheet.y, style.format(n=number), size)
            sheet.paragraph(sheet.margin + indent, parts, sheet.size[0] - 96 - indent, size)
            sheet.y -= rng.choice([3, 6])

    # Training: an email in flowing text.
    def draw_email(self) -> None:
        sheet, rng = self.sheet, self.rng
        sheet.text(sheet.margin, sheet.y, f"Subject: {self.title}", 12, bold=True)
        sheet.y -= 22
        self.lines([rng.choice(["Hello,", "Hi,", "Good morning,"])], 11)
        lines = [sentence(item) for item in self.project.items]
        for _ in range(rng.randint(2, 5)):
            lines.insert(rng.randrange(len(lines) + 1), [self.distraction()])
        size = rng.choice([10, 11])
        while lines:
            count = rng.randint(2, 6)
            parts = [part for line in lines[:count] for part in [*line, " "]]
            self.lines([parts], size)
            sheet.y -= 6
            lines = lines[count:]
        self.lines(["Thank you for your help.", self.person["name"]], size)

    # Training: a wide drawing sheet, with distances on the plan and a block of project data.
    def draw_sheet(self) -> None:
        sheet, rng, pdf = self.sheet, self.rng, self.sheet.pdf
        flipped = rng.random() < 0.4
        left, data = (560, 60) if flipped else (240, 860)
        divider = 400 if flipped else 840
        pdf.line(divider, 40, divider, 740)
        bottom, width, depth = 110, rng.choice([240, 280, 300]), 600
        pdf.setDash(12, 4)
        pdf.rect(left, bottom, width, depth)
        pdf.setDash()
        pdf.rect(left + 40, bottom + rng.randint(90, 120), width - 90, 200)
        pdf.rect(left + 50, bottom + 400, width - 130, 120)
        middle = left + width / 2
        sheet.text(middle, bottom + 200, "EXISTING HOUSE", 11, center=True)
        sheet.text(middle, bottom + 465, "NEW DADU", 11, center=True)
        sheet.text(middle, bottom - 44, "QUILLMERE LANE", 12, center=True)
        places = {
            "front_setback_ft": (left + width + 10, bottom + 200),
            "rear_setback_ft": (left + 60, bottom + 562),
            "building_gap_ft": (left + 60, bottom + 350),
            "side_setback_narrowest_ft": (left - 136, bottom + 470),
            "side_setback_average_ft": (left - 136, bottom + 440),
            "height_ft": (left + width + 10, bottom + 500),
        }
        on_plan = [i for i in self.project.items if i.field in places and rng.random() < 0.8]
        for item in on_plan:
            x, y = places[str(item.field)]
            y += rng.randint(-8, 8)
            words = item.label.upper()
            if rng.random() < 0.5:  # the value under the label, as on many drawings
                sheet.fit(x, y, words, 130, 8.5)
                sheet.fit(x, y - 11, value_of(item), 130, 8.5)
            else:
                sheet.fit(x, y, [words + " ", *value_of(item)], 130 if x < left else 250, 8.5)
        # Sizes of the house and lot, which are not answers.
        sheet.text(middle, bottom + 74, f"{rng.randint(20, 40)}'-0\"", 9, center=True)
        sheet.text(middle, bottom - 16, f"{rng.randint(25, 75)}'", 9, center=True)

        sheet.margin, sheet.y = data, 716
        sheet.text(data, sheet.y, "PROJECT DATA", 13, bold=True)
        sheet.y -= 22
        joint = rng.choice([": ", " = ", "  "])
        for item in self.project.items:
            if item not in on_plan:
                sheet.need(16)
                sheet.fit(data, sheet.y, [item.label.upper() + joint, *value_of(item)], 320, 9)
                sheet.y -= rng.choice([16, 18])

    # Validation: labels and values joined by dots, under headings.
    def draw_leaders(self) -> None:
        sheet = self.sheet
        self.heading()
        items, right = self.project.items, sheet.size[0] - 90
        for title, chosen in (
            ("About the land", [i for i in items if _group(i) == 0]),
            ("About the buildings", [i for i in items if _group(i) == 1]),
            ("Everything else", [i for i in items if _group(i) == 2]),
        ):
            if chosen:
                self.heading(title, 11)
            for item in chosen:
                sheet.need(18)
                value = value_of(item)
                start = right - sheet.width_of(value, 10)
                end = sheet.margin + sheet.width_of([item.label], 10)
                dots = int((start - end - 8) / sheet.width_of(["."], 10))
                sheet.text(sheet.margin, sheet.y, item.label, 10)
                sheet.text(end + 4, sheet.y, "." * dots, 10)
                sheet.text(start, sheet.y, value, 10)
                sheet.y -= 18

    # Validation: a memo with small headings in the margin and text on the right.
    def draw_memo(self) -> None:
        sheet = self.sheet
        self.heading()
        for title, wanted in (("Land", 0), ("Building", 1), ("Position", 2)):
            chosen = [sentence(i) for i in self.project.items if _group(i) == wanted]
            if not chosen:
                continue
            chosen.insert(self.rng.randrange(len(chosen) + 1), [self.distraction()])
            sheet.need(150)
            sheet.text(sheet.margin, sheet.y, title, 10, bold=True)
            parts = [part for line in chosen for part in [*line, " "]]
            sheet.paragraph(170, parts, sheet.size[0] - 230, 10, leading=1.7)
            sheet.y -= 14

    # Practice: labels in a row, with their values in the row below.
    def draw_matrix(self) -> None:
        sheet, columns = self.sheet, 4
        self.heading()
        self.lines([self.applicant()])
        step = (sheet.size[0] - 96) / columns
        for start in range(0, len(self.project.items), columns):
            sheet.need(50)
            chosen = self.project.items[start : start + columns]
            sheet.pdf.setFillGray(0.88)
            sheet.pdf.rect(sheet.margin, sheet.y - 18, step * len(chosen), 18, fill=1)
            sheet.pdf.setFillGray(0)
            for index, item in enumerate(chosen):
                x = sheet.margin + index * step
                sheet.pdf.rect(x, sheet.y - 38, step, 38)
                sheet.fit(x + 5, sheet.y - 12, item.label, step - 10, 9, bold=True)
                sheet.fit(x + 5, sheet.y - 32, value_of(item), step - 10, 10)
            sheet.y -= 46
        sheet.y -= 12

    # Practice: questions, with each answer on the next line.
    def draw_interview(self) -> None:
        sheet = self.sheet
        self.heading()
        lines = [(item.before.strip(), value_of(item)) for item in self.project.items]
        for _ in range(4):
            question = self.distraction().split("? ")
            place = self.rng.randrange(len(lines) + 1)
            lines.insert(place, (question[0] + "?", [question[1]]))
        for question, answer in lines:
            sheet.need(34)
            sheet.text(sheet.margin, sheet.y, question, 10, bold=True)
            sheet.text(sheet.margin + 14, sheet.y - 14, answer, 10)
            sheet.y -= 34


def value_of(item: Item) -> list:
    return [(item.mention, item.text)]


def sentence(item: Item) -> list:
    return [item.before, (item.mention, item.text), item.after]


def _group(item: Item) -> int:
    """Land, buildings, or position."""
    if item.field in ("lot_sqft", "covered_sqft", "main_homes", "adus", "application_date"):
        return 0
    return 1 if item.field in ("cottage_sqft", "total_floor_sqft", "bedrooms", "height_ft") else 2
