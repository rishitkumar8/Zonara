"""Check the fixed-pattern reader on small PDFs that each test writes."""

import io
from datetime import date

import pytest
from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from zonara.pattern_reader import read_pdf
from zonara.pdf_text import UnreadablePdf, read_text
from zonara.plan_schema import FIELDS, State
from zonara.prediction import Prediction, Status, json_schema
from zonara.reading import MAX_BYTES


def pdf(*texts, pages=None) -> bytes:
    """Write lines of text, or (x, y, text) to choose the place."""
    file = io.BytesIO()
    page = canvas.Canvas(file, pagesize=(612, 792))
    for lines in pages or [texts]:
        page.setFont("Helvetica", 10)
        for index, line in enumerate(lines):
            x, y, text = line if isinstance(line, tuple) else (50, 740 - 30 * index, line)
            page.drawString(x, y, text)
        page.showPage()
    page.save()
    return file.getvalue()


def read(*texts, **options) -> Prediction:
    return read_pdf(pdf(*texts, **options))


def found(field, *texts):
    """The one value of a field, after checking that it is the only field found."""
    prediction = read(*texts)
    others = {n for n, p in prediction.fields.items() if p.status != Status.NOT_FOUND} - {field}
    assert not others
    assert prediction.fields[field].status == Status.FOUND, prediction.fields[field]
    return prediction.fields[field].reading.value


# Fields, labels and units


@pytest.mark.parametrize(
    ("field", "line", "value"),
    [
        ("application_date", "Submitted on March 4, 2027", date(2027, 3, 4)),
        ("application_date", "Date prepared: 3/4/2027", date(2027, 3, 4)),
        ("application_date", "Filed on 2027-03-04", date(2027, 3, 4)),
        ("lot_sqft", "Lot size: 5,000 SF", 5000),
        ("lot_sqft", "Parcel area = 0.1 acre", 4356),
        ("lot_sqft", "The property is 5000 square feet.", 5000),
        ("main_homes", "Number of principal houses: 1", 1),
        ("main_homes", "Primary residences on site: 2", 2),
        ("adus", "Total ADUs after construction: 2", 2),
        ("adus", "Accessory units on site: 2", 2),
        ("bedrooms", "DADU bedrooms: 2", 2),
        ("bedrooms", "No. of bedrooms, new unit: 0", 0),
        ("cottage_sqft", "Cottage floor area: 800 sq. ft.", 800),
        ("cottage_sqft", "The DADU itself will be 800 ft².", 800),
        ("total_floor_sqft", "Floor area, house + DADU: 2,400 SF", 2400),
        ("total_floor_sqft", "Combined gross floor area on the site: 2,400 SF", 2400),
        ("covered_sqft", "Lot coverage: 1,500 SF", 1500),
        ("covered_sqft", "Building footprint, total: 1,500 SF", 1500),
        ("height_ft", "Height of the cottage: 18'-6\"", 18.5),
        ("height_ft", "Max. ridge height, new unit: 222 in", 18.5),
        ("height_ft", "The new building will stand 18.5 feet high.", 18.5),
        ("roof_rise_per_12", "Roof pitch: 6:12", 6),
        ("roof_rise_per_12", "The new roof has a 6 in 12 slope.", 6),
        ("front_setback_ft", "Front setback: 60 ft", 60),
        ("front_setback_ft", "Distance to street line: 60'", 60),
        ("side_setback_average_ft", "Average side setback: 5 ft 6 in", 5.5),
        ("side_setback_average_ft", "Side yard (avg.): 5.5 ft", 5.5),
        ("side_setback_narrowest_ft", "Min. side yard: 5'", 5),
        ("side_setback_narrowest_ft", "Narrowest side setback: 5 ft", 5),
        ("rear_setback_ft", "Setback, rear: 10 ft", 10),
        ("rear_setback_ft", "Behind the DADU, 10 ft remains to the back property line.", 10),
        ("rear_on_alley", "Abuts alley: Yes", True),
        ("rear_on_alley", "Is there an alley behind the lot? No.", False),
        ("building_gap_ft", "Building separation: 12 ft", 12),
        ("building_gap_ft", "The house and the cottage will be 12' apart.", 12),
    ],
)
def test_reads_each_field(field, line, value):
    assert found(field, line) == value


def test_every_field_has_a_test():
    cases = test_reads_each_field.pytestmark[0].args[1]
    assert {field for field, _, _ in cases} == set(FIELDS)


def test_reads_labels_above_beside_and_in_the_same_line():
    above = found("height_ft", (50, 700, "Cottage height"), (50, 686, "18 ft"))
    beside = found("height_ft", (50, 700, "Cottage height"), (300, 700, "18 ft"))
    dots = found("height_ft", "Cottage height ............... 18 ft")
    assert above == beside == dots == 18


def test_a_sentence_can_continue_on_the_next_line():
    lines = (
        (50, 700, "We measured from the average grade, and the new cottage will have a height of"),
        (50, 688, "18 ft. Nothing else is planned."),
    )
    assert found("height_ft", *lines) == 18


def test_corrects_two_swapped_letters_but_keeps_them_in_the_evidence():
    prediction = read("Rear setabck: 10 ft").fields["rear_setback_ft"]
    assert prediction.reading.value == 10
    assert prediction.snippets == ["Rear setabck: 10 ft"]


def test_ranges_and_estimates_are_marked():
    fields = read("Rear setback: 8 to 10 ft", "Cottage height: about 18 ft").fields
    rear, height = fields["rear_setback_ft"].reading, fields["height_ft"].reading
    assert (rear.state, rear.value, rear.low, rear.high) == (State.RANGE, None, 8, 10)
    assert (height.state, height.value) == (State.APPROXIMATE, 18)


# Numbers that look like answers


@pytest.mark.parametrize(
    "line",
    [
        "Main house height: 27 ft",
        "The main house has 4 bedrooms and is 27 ft tall.",
        "House front yard: 20 ft",
        "House roof slope: 8:12",
        "The fence is 6 ft high.",
        "Shed floor area: 120 SF",
        "The existing garage covers 300 SF.",
        "Driveway width: 12 ft",
        "Two parking spaces, each 20 feet long.",
        "The eaves extend 16 inches.",
        "Phone (206) 555-0110.",
        "Parcel no. 000000-1234.",
        "The main house was built in 1954.",
        "Drawings use a scale of 1/4 inch to 1 foot.",
        "Electrical service will be 200 amps.",
        "Rear setback: 5 ft min",
        "The height must be less than 32 ft.",
        "24'-0\"",
        "Page 2",
    ],
)
def test_ignores_other_numbers(line):
    fields = read(line).fields
    assert not [name for name, field in fields.items() if field.status == Status.FOUND]


def test_reads_the_proposed_column_and_not_the_limit():
    rows = [
        (50, 700, "Item"), (200, 700, "Allowed"), (300, 700, "Proposed"), (400, 700, "House today"),
        (50, 680, "Rear setback"), (200, 680, "5 ft"), (300, 680, "9 ft"), (400, 680, "30 ft"),
    ]  # fmt: skip
    assert found("rear_setback_ft", *rows) == 9


def test_each_value_takes_the_words_beside_it():
    fields = read("The cottage is 18 ft tall, 60 ft from the street line and 12 ft from the house.")
    values = {n: f.reading.value for n, f in fields.fields.items() if f.status == Status.FOUND}
    assert values == {"height_ft": 18, "front_setback_ft": 60, "building_gap_ft": 12}


# Other buildings: a neighbor, or the main house

NEXT_DOOR = [(50, 700, "Cottage height on the property next door"), (340, 700, "30 ft")]
LITTLE = [(50, 670, "Top of the little house"), (340, 670, "17 ft")]


def table(*rows):
    return [cell for row, (label, value) in enumerate(rows)
            for cell in ((50, 700 - 30 * row, label), (340, 700 - 30 * row, value))]  # fmt: skip


@pytest.mark.parametrize(
    ("lines", "value"),
    [
        (NEXT_DOOR + LITTLE, 17),
        (LITTLE + NEXT_DOOR, 17),
        (table(("Top of the little house", "17 ft"), ("Height, property next door", "30 ft")), 17),
        (["Top of the little house: 17 ft", "Cottage height on the property next door: 30 ft"], 17),
        (["The neighbor's cottage is 28 ft tall.", "Our cottage will be 18 ft tall."], 18),
        (["The neighbour's cottage is 28 ft tall.", "The new cottage will be 18 ft tall."], 18),
        (table(("Existing building height", "24 ft"), ("New building height", "19 ft")), 19),
        (table(("Existing structure height", "23 ft"), ("New structure height", "14 ft")), 14),
        (table(("Height of adjacent residence", "31 ft"), ("DADU height", "20 ft")), 20),
        (
            table(
                ("Ridge height, backyard cottage", "21 ft"),
                ("Ridge height, principal dwelling", "29 ft"),
            ),
            21,
        ),
        (table(("Main house height", "26 ft"), ("Cottage height", "16'-6\"")), 16.5),
        (["The cottage is 15 ft tall.", "The house across the street is 33 ft tall."], 15),
        (["The cottage is 16 ft tall and stands 5 ft from the neighbor's lot line."], 16),
        (table(("Cottage height", "18 ft"), ("Maximum height", "32 ft")), 18),
        (["Neighborhood Residential zone. Cottage height: 18 ft"], 18),
        (["Height of the rear house: 18 ft"], 18),
    ],
)
def test_the_height_is_the_one_of_our_cottage(lines, value):
    height = read(*lines).fields["height_ft"]
    assert (height.status, height.reading.value) == (Status.FOUND, value)


@pytest.mark.parametrize(
    ("lines", "values"),
    [
        (NEXT_DOOR, [30]),
        (["Cottage height on the property next door: 30 ft"], [30]),
        (["The neighboring cottage is 27 ft tall."], [27]),
        (["The cottage on the parcel to the west is 27 ft tall."], [27]),
        (["The two cottages, ours and the neighbor's, are 17 ft and 30 ft tall."], [17, 30]),
        (["Next door there is a cottage that is 30 ft tall. Ours is 17 ft."], [30]),
        (["Existing building height: 24 ft"], [24]),
        (table(("Main bldg height", "26 ft")), [26]),
        (table(("Primary unit height", "26 ft")), [26]),
        (table(("SFR ridge height", "26 ft")), [26]),
        (table(("Cottage height, lot to the north", "28 ft")), [28]),
        (table(("Abutter's cottage height", "28 ft")), [28]),
        (table(("Cottage height", "17 ft"), ("Cottage height, revised", "19 ft")), [17, 19]),
        (
            table(
                ("Height of the DADU (option A)", "16 ft"),
                ("Height of the DADU (option B)", "21 ft"),
            ),
            [16, 21],
        ),
        (["The cottage is 18 ft tall on sheet A1.", "The cottage is 20 ft tall on A3."], [18, 20]),
    ],
)
def test_an_uncertain_height_is_shown_and_not_chosen(lines, values):
    height = read(*lines).fields["height_ft"]
    assert (height.status, height.reading.value) == (Status.AMBIGUOUS, None)
    assert height.reason
    assert [mention.value for mention in height.reading.mentions] == values


@pytest.mark.parametrize(
    ("lines", "field"),
    [
        (table(("Maximum height", "32 ft")), "height_ft"),
        (["Maximum height: 32 ft"], "height_ft"),
        (["Height limit: 32 ft"], "height_ft"),
        (table(("Max. allowed height, cottage", "32 ft")), "height_ft"),
        (table(("Retaining wall height", "4 ft")), "height_ft"),
        (["Main house height: 27 ft"], "height_ft"),
    ],
)
def test_a_limit_or_another_object_is_not_a_height(lines, field):
    assert read(*lines).fields[field].status == Status.NOT_FOUND


@pytest.mark.parametrize(
    ("field", "ours", "theirs", "value"),
    [
        ("lot_sqft", ("Lot area", "5,200 SF"),
         ("Lot area of the adjacent parcel", "7,400 SF"), 5200),
        ("cottage_sqft", ("Cottage floor area", "750 SF"),
         ("Floor area of the cottage next door", "980 SF"), 750),
        ("covered_sqft", ("Lot coverage", "1,500 SF"),
         ("Lot coverage of the neighboring lot", "2,000 SF"), 1500),
        ("roof_rise_per_12", ("Roof pitch", "4:12"),
         ("Roof pitch, neighboring cottage", "9:12"), 4),
        ("bedrooms", ("Cottage bedrooms", "2"), ("Bedrooms in the cottage next door", "3"), 2),
    ],
)  # fmt: skip
def test_a_neighbor_never_gives_the_answer(field, ours, theirs, value):
    both = read(*table(ours, theirs)).fields[field]
    assert (both.status, both.reading.value) == (Status.FOUND, value)
    alone = read(*table(theirs)).fields[field]
    assert (alone.status, alone.reading.value) == (Status.AMBIGUOUS, None)


@pytest.mark.parametrize(
    ("field", "line", "value"),
    [
        ("side_setback_average_ft", "Averaged along the wall, the side boundary is 3 ft away.", 3),
        ("rear_setback_ft", "Rear setback to the neighbor's lot line: 5 ft", 5),
        ("rear_setback_ft", "Rear setback to the adjacent property: 6 ft", 6),
    ],
)
def test_a_distance_to_the_neighbor_is_still_a_setback(field, line, value):
    assert found(field, line) == value


def test_every_value_keeps_its_evidence_also_when_it_is_uncertain():
    lines = ["Rear setback: 5 ft", "Rear setback: 7 ft", "Lot size: 5,000 SF",
             "Cottage height on the property next door: 30 ft"]  # fmt: skip
    fields = read(*lines).fields
    shown = [f for f in fields.values() if f.status in (Status.FOUND, Status.AMBIGUOUS)]
    assert len(shown) == 3
    for field in shown:
        assert len(field.snippets) == len(field.reading.mentions) > 0
        for mention, snippet in zip(field.reading.mentions, field.snippets, strict=True):
            assert mention.text in snippet and snippet in lines
            assert mention.page == 1 and len(mention.boxes) == 1
    assert fields["height_ft"].snippets == [lines[3]]


# No guesses


def test_different_values_are_ambiguous_and_both_are_shown():
    prediction = read(pages=[["Rear setback: 5 ft"], ["Rear setback: 9 ft"]])
    rear = prediction.fields["rear_setback_ft"]
    assert (rear.status, rear.reading.state, rear.reading.value) == (
        Status.AMBIGUOUS, State.CONFLICTING, None,
    )  # fmt: skip
    assert [(m.text, m.page) for m in rear.reading.mentions] == [("5 ft", 1), ("9 ft", 2)]
    assert rear.snippets == ["Rear setback: 5 ft", "Rear setback: 9 ft"]


def test_different_ranges_are_ambiguous():
    fields = read("Rear setback: 5 to 6 ft", "Rear setback: 8 to 9 ft").fields
    assert fields["rear_setback_ft"].status == Status.AMBIGUOUS


def test_the_same_value_in_other_units_is_not_a_conflict():
    rear = read("Rear setback: 5'-6\"", "Rear setback: 66 in").fields["rear_setback_ft"]
    assert (rear.reading.state, rear.reading.value) == (State.STATED, 5.5)


def test_a_vague_label_lists_the_fields_it_could_be():
    lines = ["Setback: 7 ft", "Front setback: 60 ft", "Rear setback: 10 ft"]
    fields = read(*lines).fields
    sides = {"side_setback_average_ft", "side_setback_narrowest_ft"}
    assert {n for n, f in fields.items() if f.status == Status.AMBIGUOUS} == sides
    for name in sides:
        mention = fields[name].reading.mentions[0]
        assert (mention.text, set(mention.could_be)) == ("7 ft", sides)


def test_a_field_that_is_not_there_has_no_value():
    prediction = read("Rear setback: 10 ft")
    height = prediction.fields["height_ft"]
    assert (height.status, height.reading.state) == (Status.NOT_FOUND, State.ABSENT)
    assert prediction.special_cases.status == Status.NOT_FOUND


@pytest.mark.parametrize(
    "lines",
    [
        [(50, 700, "Cottage height"), (300, 700, "Rear setback: 10 ft")],
        ["Cottage height ="],
        [(50, 700, "The height of the cottage is"), (230, 700, ".")],
    ],
)
def test_a_label_without_a_value_is_unsupported(lines):
    height = read(*lines).fields["height_ft"]
    assert (height.status, height.reading) == (Status.UNSUPPORTED, None)
    assert "eight" in height.reason


# Special cases


def test_special_cases():
    none = read("No critical areas or other special conditions.").special_cases
    assert (none.status, none.value) == (Status.FOUND, [])
    shore = read("The parcel is in the Shoreline District.").special_cases
    assert (shore.status, shore.value) == (Status.FOUND, ["shoreline lot"])
    both = read("No special conditions apply.", "The parcel is in the Shoreline District.")
    assert (both.special_cases.status, both.special_cases.value) == (Status.AMBIGUOUS, None)


# Evidence and files


def test_the_evidence_has_the_words_page_and_place():
    height = read(pages=[["Cover"], [(50, 700, "Cottage height: 18.5 ft")]]).fields["height_ft"]
    mention = height.reading.mentions[0]
    assert (mention.text, mention.page, mention.written_unit) == ("18.5 ft", 2, "ft")
    left, bottom, right, top = mention.boxes[0]
    assert 118 < left < 126
    assert left < right < 170
    assert bottom < 703 < top


def test_the_output_is_stable():
    data = pdf("Rear setback: 5 ft", "Setback: 9 ft", "Cottage height =")
    assert read_pdf(data).model_dump_json() == read_pdf(data).model_dump_json()
    assert Prediction.model_validate_json(read_pdf(data).model_dump_json()) == read_pdf(data)


def test_the_saved_prediction_format_is_current():
    from evaluation.score import ROOT

    saved = (ROOT / "evaluation" / "prediction_v1.json").read_text(encoding="utf-8")
    assert saved == json_schema(), (
        "Run: python -m zonara.prediction > evaluation/prediction_v1.json"
    )


def scan() -> bytes:
    file = io.BytesIO()
    page = canvas.Canvas(file)
    page.drawImage(ImageReader(Image.new("RGB", (50, 50), "white")), 0, 0)
    page.save()
    return file.getvalue()


@pytest.mark.parametrize(
    ("data", "reason"),
    [
        (b"", "could not be opened"),
        (b"not a PDF", "could not be opened"),
        (pdf("Rear setback: 10 ft")[:200], "could not be opened"),
        (pdf(""), "no text"),
        (scan(), "scan"),
        (pdf(pages=[["Page"]] * 21), "1 to 20 pages"),
        (b"%PDF" + b" " * MAX_BYTES, "larger than"),
        (pdf(*["7" * 2000] * 26), "too much text"),
    ],
    ids=["empty", "not a PDF", "cut off", "blank", "scan", "long", "large", "crowded"],
)
def test_a_pdf_that_cannot_be_read_gives_no_values(data, reason):
    prediction = read_pdf(data)
    assert reason in prediction.failed
    assert {f.status for f in prediction.fields.values()} == {Status.UNSUPPORTED}
    assert all(f.reading is None and f.reason for f in prediction.fields.values())
    with pytest.raises(UnreadablePdf):
        read_text(data)
