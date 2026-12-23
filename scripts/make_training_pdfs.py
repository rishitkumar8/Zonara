"""Make made-up applications for training the plan reader, with the exact place of every answer.

    python scripts/make_training_pdfs.py --count 2000

The files go to data/training/, which is not stored in the repository. The same seed always gives
the same files. Layouts and wording are different from testset/, so a good score there means that
the reader learned to read, and did not just remember a form.
"""

import argparse
import json
import random
import shutil
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

PLAN_SHEET = (1224, 792)  # 17 by 11 inches

OUTPUT = Path(__file__).parent.parent / "data" / "training"
NOTICE = "MADE-UP APPLICATION FOR TRAINING SOFTWARE. NOT A REAL PROJECT."

AREAS = {"lot_sqft", "cottage_sqft", "total_floor_sqft", "covered_sqft"}
LENGTHS = {
    "height_ft",
    "front_setback_ft",
    "side_setback_average_ft",
    "side_setback_narrowest_ft",
    "rear_setback_ft",
    "building_gap_ft",
}

# Short names, as used on data sheets, tables and drawings.
LABELS = {
    "application_date": ["Date", "Submitted", "Date prepared", "Issue date", "Filed on"],
    "lot_sqft": ["Lot size", "Site area", "Parcel size", "Total lot area", "Property area"],
    "main_homes": [
        "Principal dwelling units",
        "Existing houses",
        "Primary residences on site",
        "Number of principal houses",
    ],
    "adus": [
        "Total ADUs after construction",
        "ADU count (existing + new)",
        "Accessory units on site, incl. proposed",
        "ADUs proposed and existing",
    ],
    "bedrooms": ["DADU bedrooms", "No. of bedrooms, new unit", "Bedroom count (DADU)", "Beds"],
    "cottage_sqft": [
        "DADU floor area",
        "New unit size",
        "Proposed DADU gross area",
        "GFA, backyard cottage",
        "Interior area of new unit",
    ],
    "total_floor_sqft": [
        "Total GFA on site",
        "Combined floor area",
        "Floor area, house + DADU",
        "Site total gross floor area",
    ],
    "covered_sqft": [
        "Lot coverage",
        "Building footprint, total",
        "Total coverage",
        "Footprint of all structures",
        "Proposed coverage area",
    ],
    "height_ft": ["DADU height", "Building height (new)", "Max. ridge height", "Overall height"],
    "roof_rise_per_12": ["Roof slope", "Slope of new roof", "Pitch", "DADU roof slope"],
    "front_setback_ft": ["Front yard", "DADU front setback", "Setback, front", "Distance to street line"],
    "side_setback_average_ft": ["Avg. side yard", "Side setback (avg)", "Mean side setback"],
    "side_setback_narrowest_ft": ["Min. side yard", "Side setback (min)", "Least side setback"],
    "rear_setback_ft": ["Rear yard", "DADU rear setback", "Setback, rear", "Distance to back line"],
    "rear_on_alley": ["Alley at rear", "Abuts alley", "Alley access behind lot", "Backs onto alley"],
    "building_gap_ft": [
        "Separation from house",
        "Distance between structures",
        "House to DADU",
        "Building separation",
    ],
}

# Sentences, as used in notes and emails. {} is the answer.
SENTENCES = {
    "application_date": ["Prepared on {}.", "This package was submitted on {}."],
    "lot_sqft": [
        "Our property measures {} in total.",
        "The parcel is {}.",
        "County records show a site of {}.",
    ],
    "main_homes": [
        "There are {} principal houses today.",
        "Number of existing main houses on the property: {}.",
    ],
    "adus": [
        "After this project the property will have {} ADUs in all.",
        "That brings the ADU total, new unit included, to {}.",
    ],
    "bedrooms": ["The new unit will have {} bedrooms.", "We are planning {} bedrooms in the DADU."],
    "cottage_sqft": [
        "The DADU itself will be {}.",
        "Gross floor area of the new unit is {}.",
        "Inside, the backyard unit measures {}.",
    ],
    "total_floor_sqft": [
        "Adding the house and the DADU gives {} of floor area.",
        "Combined gross floor area on the site comes to {}.",
    ],
    "covered_sqft": [
        "Every roofed structure taken together covers {}.",
        "The combined footprint, sheds and porches included, is {}.",
        "Proposed lot coverage is {}.",
    ],
    "height_ft": [
        "From average grade to the ridge, the DADU measures {}.",
        "The new building will stand {} high.",
    ],
    "roof_rise_per_12": ["Roof slope for the DADU will be {}.", "The new roof has a {} slope."],
    "front_setback_ft": [
        "The DADU sits {} back from the street-side property line.",
        "We are leaving a front yard of {} to the new unit.",
    ],
    "side_setback_average_ft": [
        "On average, the side yard next to the DADU is {}.",
        "The average side setback works out to {}.",
    ],
    "side_setback_narrowest_ft": [
        "At its tightest point the side yard is {}.",
        "The side setback is never less than {}.",
    ],
    "rear_setback_ft": [
        "Behind the DADU, {} remains to the back property line.",
        "The rear setback is {}.",
    ],
    "rear_on_alley": [
        "Does the property back onto an alley? {}.",
        "Alley along the rear property line: {}.",
    ],
    "building_gap_ft": [
        "The house and the DADU will be {} apart.",
        "We kept {} of open space between the two buildings.",
    ],
}

CASES = {
    "environmentally critical area": [
        "A steep slope area is mapped on the east part of the site.",
        "City maps show a wetland buffer (ECA) across the back yard.",
    ],
    "shoreline lot": [
        "This property falls inside the Shoreline District.",
        "A shoreline permit applies because the parcel is near the water.",
    ],
    "protected tree": [
        "An exceptional tree grows next to the building area and will be kept.",
        "Tree protection fencing is needed for a Tier 2 fir near the DADU.",
    ],
    "conversion of an existing building": [
        "We are turning our detached garage into the DADU.",
        "The DADU reuses the structure of an old workshop.",
    ],
    "through lot": [
        "Streets run along both the front and the back of the property.",
        "This is a through lot with two street frontages, front and rear.",
    ],
    "frequent-transit exception": [
        "We are applying the frequent transit provisions to this site.",
        "Please review under the exception for sites close to a major transit stop.",
    ],
    "stacked units": [
        "The backyard building holds two homes, one on top of the other.",
        "An upper unit will sit over a separate lower unit.",
    ],
    "shed or butterfly roof above 32 ft": [
        "The butterfly roof reaches higher than 32 feet.",
        "The high side of the shed roof goes past 32 feet.",
    ],
    "driveway or parking aisle between the buildings": [
        "Cars will pass between the two buildings to reach the parking space.",
        "The parking aisle separates the main residence from the DADU.",
    ],
    "claim for the 42 ft height limit": [
        "We request the 42-foot maximum height.",
        "Height is proposed under the 42 foot allowance.",
    ],
}
NO_CASES = [
    "Special conditions reviewed: none on this property.",
    "We went through the list of special site conditions and found none.",
    "No critical areas, shoreline, protected trees or other special conditions.",
]

# True details with numbers that are not answers. A reader must learn to ignore them.
DISTRACTIONS = [
    "Parcel no. {a:06d}-{b:04d}.",
    "Phone (206) 555-01{c:02d}.",
    "The main house was built in {y}.",
    "The main house is {h} feet tall.",
    "The main house sits {s} feet from the street.",
    "The existing shed is {q} sq ft and will be removed.",
    "The fence is {f} feet high.",
    "Drawings use a scale of 1/{e} inch to 1 foot.",
    "The house has {r} bedrooms.",
    "Two parking spaces, each {p} feet long.",
    "The eaves extend {i} inches.",
    "Electrical service will be {g} amps.",
]

LIMITS = {
    "cottage_sqft": "1,000 SF max",
    "height_ft": "32' max",
    "front_setback_ft": "15' min",
    "rear_setback_ft": "5' min",
    "side_setback_average_ft": "5' avg",
    "side_setback_narrowest_ft": "3' min",
    "building_gap_ft": "5' min",
    "covered_sqft": "50% max",
    "adus": "2 max",
}


def make_facts(rng: random.Random) -> dict:
    """A plausible project. Each fact is sometimes missing, as in real applications."""

    def exact(low, high):  # whole or half feet
        return rng.choice([float(rng.randint(low, high)), rng.randint(low * 2, high * 2) / 2])

    lot_w, lot_d = rng.choice([25, 30, 40, 45, 50, 60, 75]), rng.randint(80, 160)
    floors = rng.choice([1, 1, 2])
    width, depth = rng.randint(14, 28), rng.randint(16, 38)
    house_w, house_d = rng.randint(18, 40), rng.randint(24, 50)
    narrowest = exact(0, 9)
    facts = {
        "application_date": date(2026, 1, 21) + timedelta(days=rng.randrange(700)),
        "lot_sqft": lot_w * lot_d + rng.choice([0, 0, rng.randint(1, 99)]),
        "main_homes": rng.choice([1, 1, 1, 1, 2]),
        "adus": rng.choice([1, 1, 1, 2, 2, 3]),
        "bedrooms": rng.choice([0, 1, 1, 2, 2, 3, 4]),
        "cottage_sqft": width * depth * floors,
        "covered_sqft": width * depth + house_w * house_d + rng.randrange(400),
        "total_floor_sqft": width * depth * floors + house_w * house_d * rng.choice([1, 2]),
        "height_ft": exact(12, 40),
        "roof_rise_per_12": rng.choice([0, 1, 2, 3, 4, 4, 5, 6, 8, 10, 12]),
        "front_setback_ft": exact(8, 95),
        "side_setback_average_ft": narrowest + rng.choice([0, 0, 0.5, 1, 2]),
        "side_setback_narrowest_ft": narrowest,
        "rear_setback_ft": exact(0, 25),
        "rear_on_alley": rng.random() < 0.35,
        "building_gap_ft": exact(2, 30),
    }
    for fact in list(facts):
        if rng.random() < 0.12:
            del facts[fact]
    roll = rng.random()
    if roll < 0.55:
        facts["special_cases"] = []
    elif roll < 0.85:
        facts["special_cases"] = rng.sample(sorted(CASES), rng.choice([1, 1, 2]))
    return facts


def write_value(rng: random.Random, fact: str, value) -> str:
    """Write a value in one of the ways that people write it."""
    if fact == "application_date":
        return rng.choice(
            [
                f"{value:%B} {value.day}, {value.year}",
                f"{value:%b} {value.day}, {value.year}",
                f"{value.month}/{value.day}/{value.year}",
                f"{value:%Y-%m-%d}",
            ]
        )
    if fact == "rear_on_alley":
        return rng.choice([("Yes", "No"), ("YES", "NO"), ("Y", "N")])[not value]
    if fact == "roof_rise_per_12":
        return rng.choice([f"{value}:12", f"{value}/12", f"{value} in 12"])
    if fact in AREAS:
        number = rng.choice([f"{value:,}", f"{value:,}", str(value)])
        return number + rng.choice([" SF", " sq. ft.", " square feet", " sf", " ft²"])
    if fact in LENGTHS:
        whole, inches = int(value), round((value - int(value)) * 12)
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


def distraction(rng: random.Random) -> str:
    return rng.choice(DISTRACTIONS).format(
        a=rng.randrange(10**6),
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


@dataclass
class Sheet:
    """Draws text, and remembers where each answer is."""

    pdf: Canvas
    size: tuple[float, float]
    font: str = "Helvetica"
    page: int = 1
    answers: list[dict] = field(default_factory=list)

    def text(self, x, y, parts, size=10, bold=False, center=False) -> None:
        """`parts` is text, or a list of text and (fact, text) pairs."""
        parts = [parts] if isinstance(parts, str) else parts
        font = {"Helvetica": "Helvetica-Bold", "Times-Roman": "Times-Bold", "Courier": "Courier-Bold"}
        font = font[self.font] if bold else self.font
        line = "".join(part if isinstance(part, str) else part[1] for part in parts)
        if center:
            x -= stringWidth(line, font, size) / 2
        self.pdf.setFont(font, size)
        self.pdf.drawString(x, y, line)
        for part in parts:
            words = part if isinstance(part, str) else part[1]
            width = stringWidth(words, font, size)
            if not isinstance(part, str):
                box = [round(n, 1) for n in (x, y - size * 0.25, x + width, y + size * 0.8)]
                self.answers.append(
                    {"page": self.page, "fact": part[0], "text": words, "box": box}
                )
            x += width

    def paragraph(self, x, y, sentences, width, size=10) -> float:
        """Wrap sentences. A value stays on one line. A sentence about a special case may be split,
        and then each line of it is a separate answer."""
        pieces = []
        for sentence in sentences:
            for part in [sentence] if isinstance(sentence, str) else sentence:
                if isinstance(part, str):
                    pieces += [word + " " for word in part.split(" ")]
                    pieces[-1] = pieces[-1][:-1]
                elif part[0].startswith("special_cases"):
                    pieces += [(part[0], word + " ") for word in part[1].split(" ")]
                    pieces[-1] = (part[0], pieces[-1][1][:-1])
                else:
                    pieces.append(part)
            pieces.append(" ")
        line, used = [], 0
        for piece in pieces:
            words = piece if isinstance(piece, str) else piece[1]
            piece_width = stringWidth(words, self.font, size)
            if used + piece_width > width and line:
                self.text(x, y, _join(line), size)
                y -= size * 1.5
                line, used = [], 0
                if words == " ":
                    continue
            line.append(piece)
            used += piece_width
        self.text(x, y, _join(line), size)
        return y - size * 1.5

    def next_page(self) -> None:
        self.pdf.showPage()
        self.pdf.setPageSize(self.size)
        self.page += 1


def _join(line: list) -> list:
    """Join neighboring words of one answer."""
    joined = []
    for piece in line:
        last = joined[-1] if joined else None
        if isinstance(piece, tuple) and isinstance(last, tuple) and last[0] == piece[0]:
            joined[-1] = (piece[0], last[1] + piece[1])
        else:
            joined.append(piece)
    return joined


class Application:
    """One made-up project, drawn in one layout."""

    def __init__(self, rng: random.Random, facts: dict, layout: str, path: Path):
        self.rng, self.facts, self.layout = rng, facts, layout
        size = PLAN_SHEET if layout == "sheet" else letter
        # invariant leaves out the creation time, so the same seed gives the same file.
        pdf = Canvas(str(path), pagesize=size, invariant=True)
        self.sheet = Sheet(pdf, size, rng.choice(["Helvetica", "Helvetica", "Times-Roman", "Courier"]))
        self.order = [fact for fact in LABELS if fact in facts]
        if rng.random() < 0.6:
            rng.shuffle(self.order)
        getattr(self, f"draw_{layout}")()
        pdf.showPage()
        pdf.save()

    def value(self, fact: str) -> tuple[str, str]:
        return fact, write_value(self.rng, fact, self.facts[fact])

    def label(self, fact: str) -> str:
        label = self.rng.choice(LABELS[fact])
        return label.upper() if self.capitals else label

    @property
    def capitals(self) -> bool:
        return self.layout == "sheet"

    def sentence(self, fact: str) -> list:
        before, after = self.rng.choice(SENTENCES[fact]).split("{}")
        value = self.value(fact)
        if value[1].endswith("."):  # "sq. ft." already ends the sentence
            after = after.removesuffix(".")
        return [before, value, after]

    def conditions(self) -> list:
        """Sentences about special cases. Their whole text is the answer."""
        cases = self.facts.get("special_cases")
        if cases is None:
            return []
        if not cases:
            return [[("special_cases:none", self.rng.choice(NO_CASES))]]
        return [[(f"special_cases:{case}", self.rng.choice(CASES[case]))] for case in cases]

    def footer(self) -> None:
        self.sheet.text(40, 22, NOTICE, 7)

    # Layout 1: labels above values, in two or three columns.
    def draw_cards(self) -> None:
        sheet, columns = self.sheet, self.rng.choice([2, 3])
        sheet.text(48, 740, "Project data sheet", 18, bold=True)
        sheet.text(48, 722, distraction(self.rng), 8)
        step = 516 / columns
        for index, fact in enumerate(self.order):
            x, y = 48 + index % columns * step, 685 - index // columns * 48
            label = self.label(fact)
            while stringWidth(label, sheet.font, 8) > step - 10:
                label = label.rsplit(" ", 1)[0]
            sheet.text(x, y, label, 8)
            sheet.text(x, y - 16, [self.value(fact)], 12, bold=self.rng.random() < 0.5)
        y = 685 - (len(self.order) // columns + 1) * 48
        for line in [*self.conditions(), distraction(self.rng), distraction(self.rng)]:
            y = sheet.paragraph(48, y, [line], 510, 9) - 4
        self.footer()

    # Layout 2: a table with the city's limit beside the proposed value.
    def draw_compare(self) -> None:
        sheet, y = self.sheet, 690
        limit_first = self.rng.random() < 0.5
        sheet.text(48, 740, "Zoning summary", 16, bold=True)
        columns = (300, 420) if limit_first else (420, 300)
        for x, title in zip((48, *columns), ("Item", "Allowed", "Proposed"), strict=True):
            sheet.text(x, 712, title, 10, bold=True)
        for fact in self.order:
            sheet.text(48, y, self.label(fact), 9.5)
            sheet.text(columns[0], y, LIMITS.get(fact, "-"), 9.5)
            sheet.text(columns[1], y, [self.value(fact)], 9.5)
            sheet.pdf.line(48, y - 7, 564, y - 7)
            y -= 24
        for line in [*self.conditions(), distraction(self.rng)]:
            y = sheet.paragraph(48, y - 6, [line], 510, 9)
        self.footer()

    # Layout 3: numbered notes in small type.
    def draw_notes(self) -> None:
        sheet, y = self.sheet, 715
        sheet.text(48, 745, "General notes", 14, bold=True)
        lines = [self.sentence(fact) for fact in self.order] + self.conditions()
        lines += [distraction(self.rng) for _ in range(5)]
        self.rng.shuffle(lines)
        for number, line in enumerate(lines, 1):
            sheet.text(48, y, f"{number}.", 9)
            y = sheet.paragraph(70, y, [line], 490, 9) - 6
        self.footer()

    # Layout 4: an email in flowing text.
    def draw_email(self) -> None:
        sheet, y = self.sheet, 720
        sheet.text(48, 745, "Subject: DADU permit questions", 12, bold=True)
        lines = [self.sentence(fact) for fact in self.order]
        for _ in range(4):
            lines.insert(self.rng.randrange(len(lines) + 1), distraction(self.rng))
        y = sheet.paragraph(48, y, ["Hello,"], 500, 11) - 8
        while lines:
            count = self.rng.randint(3, 6)
            y = sheet.paragraph(48, y, lines[:count], 510, 11) - 8
            lines = lines[count:]
        for line in self.conditions():
            y = sheet.paragraph(48, y, [line], 510, 11) - 8
        sheet.paragraph(48, y, ["Thank you for your help."], 500, 11)
        self.footer()

    # Layout 5: a wide drawing sheet, with distances on the plan and a block of project data.
    def draw_sheet(self) -> None:
        sheet, rng = self.sheet, self.rng
        pdf, on_plan = sheet.pdf, [f for f in self.order if f in LENGTHS and rng.random() < 0.8]
        pdf.rect(24, 40, 1176, 728)
        pdf.line(860, 40, 860, 768)

        left, bottom, width, depth = 250, 110, 300, 600
        pdf.setDash(12, 4)
        pdf.rect(left, bottom, width, depth)
        pdf.setDash()
        pdf.rect(left + 50, bottom + 110, 200, 210)
        pdf.rect(left + 60, bottom + 400, 150, 130)
        sheet.text(left + 150, bottom + 215, "EXISTING HOUSE", 11, center=True)
        sheet.text(left + 135, bottom + 465, "NEW DADU", 11, center=True)
        sheet.text(left + 150, bottom - 40, rng.choice(["STREET", "AVENUE SW", "NE 60TH ST"]), 12, center=True)
        places = {
            "front_setback_ft": (left + width + 14, bottom + 200),
            "rear_setback_ft": (left + 150, bottom + 562),
            "building_gap_ft": (left + 150, bottom + 356),
            "side_setback_narrowest_ft": (left - 130, bottom + 470),
            "side_setback_average_ft": (left - 130, bottom + 440),
            "height_ft": (640, 700),
        }
        for fact in on_plan:
            x, y = places[fact]
            sheet.text(x, y, [self.label(fact) + " ", self.value(fact)], 9)
        # Sizes of the house and lot, which are not answers.
        sheet.text(left + 150, bottom + 98, f"{rng.randint(20, 40)}'-0\"", 9, center=True)
        sheet.text(left + 150, bottom - 16, f"{rng.randint(25, 75)}'", 9, center=True)

        sheet.text(880, 740, "PROJECT DATA", 14, bold=True)
        y = 712
        for fact in self.order:
            if fact not in on_plan:
                sheet.text(880, y, [self.label(fact) + rng.choice([": ", " = "]), self.value(fact)], 9)
                y -= 20
        for line in [*self.conditions(), distraction(rng), distraction(rng)]:
            y = sheet.paragraph(880, y - 4, [line], 300, 9)
        self.footer()


LAYOUTS = ("cards", "compare", "notes", "email", "sheet")


def make(count: int, folder: Path, seed: int = 1) -> None:
    pdfs = folder / "pdfs"
    if pdfs.exists():
        shutil.rmtree(pdfs)
    pdfs.mkdir(parents=True)
    with (folder / "answers.jsonl").open("w", encoding="utf-8") as out:
        for number in range(1, count + 1):
            rng = random.Random(f"{seed}-{number}")
            facts, layout = make_facts(rng), LAYOUTS[number % len(LAYOUTS)]
            app_id = f"T{number:04d}"
            drawn = Application(rng, facts, layout, pdfs / f"{app_id}.pdf")
            row = {"id": app_id, "layout": layout, "facts": facts, "answers": drawn.sheet.answers}
            out.write(json.dumps(row, default=str) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--count", type=int, default=2000)
    args = parser.parse_args()
    make(args.count, OUTPUT)
    print(f"Wrote {args.count} applications to {OUTPUT}")


if __name__ == "__main__":
    main()
