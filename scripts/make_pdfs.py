"""Draw a PDF for each made-up application.

    python scripts/make_pdfs.py practice

There are three layouts, so that reading them is not just a matter of matching one form:
form (a table), letter (sentences) and drawings (some numbers appear only on the drawings).
A fact missing from the data is left out of the PDF too.
"""

import argparse
from datetime import date
from pathlib import Path

import yaml
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

TESTSET = Path(__file__).parent.parent / "testset"
WIDTH, HEIGHT = letter
MARGIN = inch
NOTICE = "Made-up application for testing software. Not a real project."

# fact -> (label in tables, sentence in letters)
FACTS = {
    "lot_sqft": ("Lot area", "The lot is {} sq ft."),
    "main_homes": ("Main homes on the lot", "Main homes on the lot: {}."),
    "adus": (
        "Accessory dwelling units, including the new cottage",
        "Counting the new cottage, accessory dwelling units on the lot will total {}.",
    ),
    "bedrooms": ("Bedrooms in the cottage", "Bedrooms in the cottage: {}."),
    "cottage_sqft": (
        "Cottage gross floor area",
        "The cottage has {} sq ft of gross floor area.",
    ),
    "total_floor_sqft": (
        "Total floor area, all buildings",
        "All buildings together have {} sq ft of floor area.",
    ),
    "covered_sqft": (
        "Area covered by all buildings",
        "All buildings together cover {} sq ft of the lot.",
    ),
    "height_ft": ("Cottage height", "The cottage is {} ft tall."),
    "roof_rise_per_12": ("Cottage roof pitch", "Its roof pitch is {}."),
    "front_setback_ft": (
        "Cottage to front lot line",
        "The cottage is {} ft from the front lot line.",
    ),
    "side_setback_average_ft": (
        "Cottage to side lot line, average",
        "Its distance to the nearest side lot line averages {} ft.",
    ),
    "side_setback_narrowest_ft": (
        "Cottage to side lot line, narrowest",
        "The narrowest distance to that side line is {} ft.",
    ),
    "rear_setback_ft": (
        "Cottage to rear lot line",
        "The cottage is {} ft from the rear lot line.",
    ),
    "rear_on_alley": ("Rear lot line is on an alley", "Is the rear lot line on an alley? {}."),
    "building_gap_ft": (
        "Gap between the house and the cottage",
        "The gap between the house and the cottage is {} ft.",
    ),
}

# In the drawings layout, these appear only on the site plan or the elevation.
ONLY_ON_DRAWINGS = {
    "height_ft",
    "roof_rise_per_12",
    "front_setback_ft",
    "side_setback_average_ft",
    "side_setback_narrowest_ft",
    "rear_setback_ft",
    "rear_on_alley",
    "building_gap_ft",
}

SPECIAL_CASES = {
    "environmentally critical area": "Part of the lot is in a mapped environmentally critical area.",
    "shoreline lot": "The lot is in the shoreline district.",
    "protected tree": "A protected tree stands beside the proposed cottage.",
    "conversion of an existing building": "The cottage will be made by converting the existing garage.",
    "through lot": "The lot has a street at the front and another at the rear.",
    "frequent-transit exception": "The owner requests the exception for lots near frequent transit.",
    "stacked units": "The new building has one unit above another.",
    "shed or butterfly roof above 32 ft": "The cottage has a shed roof that rises above 32 ft.",
    "driveway or parking aisle between the buildings": (
        "A driveway runs between the house and the cottage."
    ),
    "claim for the 42 ft height limit": "The owner asks to use the 42 ft height limit.",
    "Queen Anne Boulevard lot": "The front of the lot is on Queen Anne Boulevard.",
    "corner lot without a confirmed front": (
        "The lot is on a street corner. The city has not confirmed which street is the front."
    ),
}
NO_SPECIAL_CASES = "The owner checked the city's list of special site conditions. None apply."


def show(fact: str, value) -> str:
    """Write a value the way it appears in the PDF."""
    if fact == "rear_on_alley":
        return "Yes" if value else "No"
    if fact == "roof_rise_per_12":
        return f"{value}:12" if value else "flat (0:12)"
    return f"{value:,}"


def site_conditions(facts: dict) -> str | None:
    if "special_cases" not in facts:
        return None
    return " ".join(SPECIAL_CASES[case] for case in facts["special_cases"]) or NO_SPECIAL_CASES


def make_pdf(app_id: str, application: dict, path: Path) -> None:
    facts, layout = application["facts"], application["layout"]
    # invariant leaves out the creation time, so the same data gives the same file.
    pdf = Canvas(str(path), pagesize=letter, invariant=True)
    pdf.setTitle(f"Backyard cottage application {app_id}")

    y = _page_header(pdf, app_id, "Backyard cottage application")
    if layout == "letter":
        _letter(pdf, facts, y)
    else:
        hidden = ONLY_ON_DRAWINGS if layout == "drawings" else set()
        _form(pdf, {k: v for k, v in facts.items() if k not in hidden}, y)
    pdf.showPage()

    _page_header(pdf, app_id, "Site plan")
    _site_plan(pdf, facts, application["site"])
    pdf.showPage()

    if layout == "drawings":
        _page_header(pdf, app_id, "Cottage elevation")
        _elevation(pdf, facts, application["site"])
        pdf.showPage()
    pdf.save()


def _page_header(pdf: Canvas, app_id: str, title: str) -> float:
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(MARGIN, HEIGHT - MARGIN, title)
    pdf.setFont("Helvetica", 9)
    pdf.drawRightString(WIDTH - MARGIN, HEIGHT - MARGIN, f"Application {app_id}")
    pdf.drawString(MARGIN, 0.6 * inch, NOTICE)
    return HEIGHT - MARGIN - 30


def _form(pdf: Canvas, facts: dict, y: float) -> None:
    rows = [["Application date", _long_date(facts["application_date"])]]
    for fact, (label, _) in FACTS.items():
        if fact in facts:
            unit = " sq ft" if fact.endswith("_sqft") else " ft" if fact.endswith("_ft") else ""
            rows.append([label, show(fact, facts[fact]) + unit])
    table = Table(rows, colWidths=[4 * inch, 2.5 * inch], rowHeights=22)
    table.setStyle(
        TableStyle([("GRID", (0, 0), (-1, -1), 0.5, "gray"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")])
    )
    _, height = table.wrapOn(pdf, WIDTH, HEIGHT)
    table.drawOn(pdf, MARGIN, y - height)
    if conditions := site_conditions(facts):
        _paragraph(pdf, f"<b>Site conditions:</b> {conditions}", y - height - 20)


def _letter(pdf: Canvas, facts: dict, y: float) -> None:
    def sentences(names):
        return " ".join(FACTS[n][1].format(show(n, facts[n])) for n in names if n in facts)

    names = list(FACTS)
    split = names.index("height_ft")
    y = _paragraph(pdf, _long_date(facts["application_date"]), y)
    y = _paragraph(pdf, "To the permit office,", y)
    y = _paragraph(pdf, "We plan to build a detached cottage behind or beside our home.", y)
    y = _paragraph(pdf, sentences(names[:split]), y)
    y = _paragraph(pdf, sentences(names[split:]), y)
    if conditions := site_conditions(facts):
        y = _paragraph(pdf, conditions, y)
    _paragraph(pdf, "A site plan is on the next page.", y)


def _paragraph(pdf: Canvas, text: str, y: float) -> float:
    style = getSampleStyleSheet()["BodyText"]
    style.fontSize, style.leading = 11, 16
    paragraph = Paragraph(text, style)
    _, height = paragraph.wrapOn(pdf, WIDTH - 2 * MARGIN, HEIGHT)
    paragraph.drawOn(pdf, MARGIN, y - height)
    return y - height - 10


def _site_plan(pdf: Canvas, facts: dict, site: dict) -> None:
    lot_w, lot_d = site["lot"]
    scale = min(500 / lot_d, 250 / lot_w)
    left, bottom = (WIDTH - lot_w * scale) / 2, MARGIN + 30

    def at(x, y):
        return left + x * scale, bottom + y * scale

    pdf.setLineWidth(1.5)
    pdf.rect(left, bottom, lot_w * scale, lot_d * scale)
    pdf.setLineWidth(1)

    x, y, w, d = site["house"]
    pdf.rect(*at(x, y), w * scale, d * scale)
    _center(pdf, *at(x + w / 2, y + d / 2), "House")

    cx, cy, cw, cd = site["cottage"]
    front_x = site.get("front_half_side_setback", cx)  # the wall can step in halfway
    corners = [(front_x, cy), (cx + cw, cy), (cx + cw, cy + cd), (cx, cy + cd)]
    corners += [(cx, cy + cd / 2), (front_x, cy + cd / 2)]
    outline = pdf.beginPath()
    outline.moveTo(*at(*corners[0]))
    for corner in corners[1:]:
        outline.lineTo(*at(*corner))
    outline.close()
    pdf.drawPath(outline)
    _center(pdf, *at(cx + cw / 2 + (front_x - cx) / 2, cy + cd / 2), "Cottage")

    _center(pdf, left + lot_w * scale / 2, bottom - 28, "Street (front lot line)")
    if "rear_on_alley" in facts:
        rear = "Alley" if facts["rear_on_alley"] else "Neighboring lot, no alley"
        _center(pdf, left + lot_w * scale / 2, bottom + lot_d * scale + 8, rear)
    if "lot_sqft" in facts:
        _center(pdf, left + lot_w * scale / 2, bottom - 13, f"Lot {lot_w} ft wide, {lot_d} ft deep")

    line_x = left + lot_w * scale + 12
    if "front_setback_ft" in facts:
        text = f"Front {show('', facts['front_setback_ft'])} ft"
        _dimension(pdf, line_x, at(0, 0)[1], at(0, cy)[1], text)
    if "rear_setback_ft" in facts:
        text = f"Rear {show('', facts['rear_setback_ft'])} ft"
        _dimension(pdf, line_x, at(0, cy + cd)[1], at(0, lot_d)[1], text)
    if "building_gap_ft" in facts:
        low, high = (cy + cd, y) if cy < y else (y + d, cy)
        gap_x = left - 12
        text = f"Gap {show('', facts['building_gap_ft'])} ft"
        _dimension(pdf, gap_x, at(0, low)[1], at(0, high)[1], text, text_on_left=True)
    if "side_setback_narrowest_ft" in facts:
        text_y = at(0, cy + cd / 2)[1] + 2
        narrowest = show("", facts["side_setback_narrowest_ft"])
        average = show("", facts["side_setback_average_ft"])
        pdf.drawRightString(left - 6, text_y, f"Side {narrowest} ft at narrowest,")
        pdf.drawRightString(left - 6, text_y - 11, f"{average} ft on average")


def _elevation(pdf: Canvas, facts: dict, site: dict) -> None:
    scale, base, left = 8, 3.5 * inch, 2.4 * inch
    width = site["cottage"][2] * scale
    # Use fixed proportions, so the drawing does not give away a missing height or pitch.
    wall, peak = 1.8 * inch, 2.6 * inch
    if facts.get("roof_rise_per_12") == 0:
        peak = wall
    pdf.line(left - 40, base, left + width + 60, base)
    pdf.rect(left, base, width, wall)
    if "shed or butterfly roof above 32 ft" in facts.get("special_cases", []):
        pdf.line(left, base + wall, left + width, base + peak)
        pdf.line(left + width, base + peak, left + width, base + wall)
    else:
        pdf.line(left, base + wall, left + width / 2, base + peak)
        pdf.line(left + width / 2, base + peak, left + width, base + wall)
    if "height_ft" in facts:
        text = f"Height {show('', facts['height_ft'])} ft"
        _dimension(pdf, left + width + 20, base, base + peak, text)
    if "roof_rise_per_12" in facts:
        pitch = show("roof_rise_per_12", facts["roof_rise_per_12"])
        _center(pdf, left + width / 2, base + peak + 14, f"Roof pitch {pitch}")
    _center(pdf, left + width / 2, base - 20, "Front of cottage. Drawing is not to scale.")


def _dimension(pdf: Canvas, x, low, high, text, text_on_left=False) -> None:
    pdf.line(x, low, x, high)
    for y in (low, high):
        pdf.line(x - 4, y, x + 4, y)
    draw = pdf.drawRightString if text_on_left else pdf.drawString
    draw(x - 7 if text_on_left else x + 7, (low + high) / 2 - 3, text)


def _center(pdf: Canvas, x, y, text) -> None:
    pdf.drawCentredString(x, y, text)


def _long_date(day: date) -> str:
    return f"{day:%B} {day.day}, {day.year}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("set_name", choices=["practice", "locked"])
    folder = TESTSET / parser.parse_args().set_name
    applications = yaml.safe_load((folder / "applications.yaml").read_text(encoding="utf-8"))
    (folder / "pdfs").mkdir(exist_ok=True)
    for app_id, application in applications.items():
        make_pdf(app_id, application, folder / "pdfs" / f"{app_id}.pdf")
    print(f"Wrote {len(applications)} PDFs to {folder / 'pdfs'}")


if __name__ == "__main__":
    main()
