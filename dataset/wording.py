"""The words used in made-up applications. Each split has its own, so that a good validation or
practice score cannot come from remembering a phrase.

In LABELS a value stands beside the words. In SENTENCES, {} is the value.
People, streets, towns and companies are invented. Phone numbers use the 555-01 range, which is
reserved for fiction, and parcel numbers start with 000000, which no real parcel uses.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Wording:
    labels: dict[str, list[str]]
    sentences: dict[str, list[str]]
    cases: dict[str, list[str]]
    no_cases: list[str]
    distractions: list[str]  # sentences with numbers that are not answers
    decoys: list[tuple[str, str]]  # labels and a kind of value, for something else on the site
    vague: list[tuple[str, tuple[str, ...]]]  # a label that could mean any of these fields
    titles: list[str]
    recap: list[str]  # introduces values that were already given
    applicant: str
    notice: str


SETBACKS = (
    "front_setback_ft",
    "side_setback_average_ft",
    "side_setback_narrowest_ft",
    "rear_setback_ft",
)
BUILDING_AREAS = ("cottage_sqft", "total_floor_sqft", "covered_sqft")

FIRST_NAMES = [
    "Avery", "Blair", "Casey", "Devon", "Emery", "Frankie", "Harper", "Indra", "Jules", "Kiran",
    "Lennox", "Marlow", "Noor", "Oakley", "Perrin", "Quinn", "Remy", "Sasha", "Tatum", "Wren",
]  # fmt: skip
SURNAMES = [
    "Applewhisk", "Brindlemoor", "Cobblewick", "Dunfeather", "Elderquill", "Fennworthy",
    "Gladhollow", "Hazelthorpe", "Inkpenny", "Juniperry", "Kettlebourne", "Larkspindle",
    "Mossgrove-Tull", "Nettlefold-Oak", "Otterbrook-Lane", "Pebblecroft", "Quillfeather",
    "Rookhampton", "Saffronby", "Thistledune",
]  # fmt: skip
STREETS = [
    "Quillmere Lane", "Bramblecask Street", "Old Lanternfish Road", "Tansywick Avenue",
    "Mothlight Court", "Copperfinch Way", "Dapplemere Drive", "Humblebrook Place",
]  # fmt: skip
TOWNS = ["Exampleton", "Samplebury", "Fictionville", "Placeholder Falls"]
FIRMS = ["Paper Cottage Studio", "Imaginary Drafting Co.", "Pretend & Daughters Design"]

TRAIN = Wording(
    labels={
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
        "height_ft": [
            "DADU height",
            "Building height (new)",
            "Max. ridge height, new unit",
            "Overall height, DADU",
        ],
        "roof_rise_per_12": ["Roof slope", "Slope of new roof", "Pitch", "DADU roof slope"],
        "front_setback_ft": [
            "Front yard",
            "DADU front setback",
            "Setback, front",
            "Distance to street line",
        ],
        "side_setback_average_ft": ["Avg. side yard", "Side setback (avg)", "Mean side setback"],
        "side_setback_narrowest_ft": ["Min. side yard", "Side setback (min)", "Least side setback"],
        "rear_setback_ft": [
            "Rear yard",
            "DADU rear setback",
            "Setback, rear",
            "Distance to back line",
        ],
        "rear_on_alley": [
            "Alley at rear",
            "Abuts alley",
            "Alley access behind lot",
            "Backs onto alley",
        ],
        "building_gap_ft": [
            "Separation from house",
            "Distance between structures",
            "House to DADU",
            "Building separation",
        ],
    },
    sentences={
        "application_date": ["Prepared on {}.", "This package was submitted on {}."],
        "lot_sqft": [
            "Our property measures {} in total.",
            "The parcel is {}.",
            "County records show a site of {}.",
        ],
        "main_homes": [
            "Principal houses standing today: {}.",
            "Number of existing main houses on the property: {}.",
        ],
        "adus": [
            "ADUs on the property after this project, in all: {}.",
            "That brings the ADU total, new unit included, to {}.",
        ],
        "bedrooms": [
            "The bedroom count for the new unit is {}.",
            "Bedrooms planned in the DADU: {}.",
        ],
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
        "roof_rise_per_12": [
            "Roof slope for the DADU will be {}.",
            "The new roof has a {} slope.",
        ],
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
            "The least side setback anywhere along the DADU is {}.",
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
    },
    cases={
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
    },
    no_cases=[
        "Special conditions reviewed: none on this property.",
        "We went through the list of special site conditions and found none.",
        "No critical areas, shoreline, protected trees or other special conditions.",
    ],
    distractions=[
        "Parcel no. 000000-{b:04d}.",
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
    ],
    decoys=[
        ("Main house height", "length"),
        ("House front yard", "length"),
        ("Shed floor area", "area"),
        ("House bedrooms", "count"),
        ("Fence height", "length"),
        ("Driveway width", "length"),
        ("House roof slope", "pitch"),
        ("Deck area", "area"),
    ],
    vague=[("Setback", SETBACKS), ("Area", BUILDING_AREAS)],
    titles=[
        "Project data sheet",
        "Zoning summary",
        "DADU permit package",
        "Site and building information",
        "General notes",
    ],
    recap=["To repeat the main figures:", "Summary of key numbers.", "For quick reference:"],
    applicant="Owner {name}, {address}",
    notice="MADE-UP APPLICATION FOR TRAINING SOFTWARE. NOT A REAL PROJECT.",
)

VALIDATION = Wording(
    labels={
        "application_date": ["Application received", "Lodged"],
        "lot_sqft": ["Land area", "Area of parcel"],
        "main_homes": ["Main residences", "Primary houses, count"],
        "adus": ["Accessory dwellings, total", "ADU total with this one"],
        "bedrooms": ["Sleeping rooms, backyard home", "Backyard home: bedrooms"],
        "cottage_sqft": ["Backyard home, floor space", "Size of backyard home"],
        "total_floor_sqft": ["Floor space, every building", "All floors, all buildings"],
        "covered_sqft": ["Ground covered by buildings", "Roofed area on the lot"],
        "height_ft": ["Backyard home, top of roof", "Height of backyard home"],
        "roof_rise_per_12": ["Rise and run of roof", "Roof angle (rise in 12)"],
        "front_setback_ft": ["Backyard home to street boundary", "Clear of front boundary"],
        "side_setback_average_ft": ["Side boundary, typical distance", "Side boundary (averaged)"],
        "side_setback_narrowest_ft": ["Side boundary, closest point", "Side boundary at nearest"],
        "rear_setback_ft": ["Clear of back boundary", "Backyard home to back boundary"],
        "rear_on_alley": ["Lane behind the property (alley)", "Back boundary meets an alley"],
        "building_gap_ft": ["Space between homes", "Main residence to backyard home"],
    },
    sentences={
        "application_date": ["We sent this application in on {}."],
        "lot_sqft": ["The land we own covers {}."],
        "main_homes": ["Main residences on our land: {}."],
        "adus": ["Counting this one, accessory dwellings will number {}."],
        "bedrooms": ["Sleeping rooms in the backyard home: {}."],
        "cottage_sqft": ["The backyard home offers {} of floor space."],
        "total_floor_sqft": ["Taking every building and every floor, we reach {}."],
        "covered_sqft": ["Seen from above, buildings take up {} of the ground."],
        "height_ft": ["The top of the backyard home will be {} above the ground."],
        "roof_rise_per_12": ["Its roof rises at {}."],
        "front_setback_ft": ["Between the backyard home and the street boundary there is {}."],
        "side_setback_average_ft": ["Averaged along the wall, the side boundary is {} away."],
        "side_setback_narrowest_ft": ["The closest corner comes within {} of the side boundary."],
        "rear_setback_ft": ["It stands {} clear of the back boundary."],
        "rear_on_alley": ["Is there an alley behind us? {}."],
        "building_gap_ft": ["You can walk through a space of {} between the two homes."],
    },
    cases={
        "environmentally critical area": [
            "Part of our land is mapped as a landslide-prone critical area."
        ],
        "shoreline lot": ["Our land is close enough to the lake for shoreline rules."],
        "protected tree": ["A very large cedar that must stay is close to the work."],
        "conversion of an existing building": [
            "The backyard home will be the old garage, rebuilt inside."
        ],
        "through lot": ["There is a public street at each end of our land."],
        "frequent-transit exception": [
            "We are using the rule for homes near frequent buses and trains."
        ],
        "stacked units": ["One backyard home is built above another."],
        "shed or butterfly roof above 32 ft": [
            "The upper edge of the single-slope roof is above 32 ft."
        ],
        "driveway or parking aisle between the buildings": [
            "Our driveway runs through the space between the homes."
        ],
        "claim for the 42 ft height limit": ["We are asking for the taller limit of 42 ft."],
    },
    no_cases=["None of the city's special situations affect our land."],
    distractions=[
        "The main residence dates from {y}.",
        "Our garden wall is {f} ft tall.",
        "A tool shed of {q} sq ft stays where it is.",
        "Call (206) 555-01{c:02d} with questions.",
        "The main residence has {r} sleeping rooms and is {h} ft tall.",
        "Tax lot 000000-{b:04d}.",
        "The parking pad is {p} ft long.",
    ],
    decoys=[
        ("Main residence, top of roof", "length"),
        ("Tool shed, floor space", "area"),
        ("Garden wall", "length"),
        ("Main residence: sleeping rooms", "count"),
        ("Main residence to street boundary", "length"),
    ],
    vague=[("Distance to boundary", SETBACKS), ("Square footage", BUILDING_AREAS)],
    titles=["Backyard home proposal", "Our plans in figures"],
    recap=["Once more, the figures that matter most:"],
    applicant="Submitted for {name} of {address}",
    notice="Invented proposal used to tune software. It describes no real place or person.",
)

PRACTICE = Wording(
    labels={
        "application_date": ["Intake day"],
        "lot_sqft": ["Lot extent"],
        "main_homes": ["Houses (main)"],
        "adus": ["ADUs, final number"],
        "bedrooms": ["Carriage house bedrooms"],
        "cottage_sqft": ["Carriage house GFA"],
        "total_floor_sqft": ["GFA, whole lot"],
        "covered_sqft": ["Footprints added up"],
        "height_ft": ["Carriage house height"],
        "roof_rise_per_12": ["Carriage house roof"],
        "front_setback_ft": ["To front line"],
        "side_setback_average_ft": ["To side line, mean"],
        "side_setback_narrowest_ft": ["To side line, tightest"],
        "rear_setback_ft": ["To rear line"],
        "rear_on_alley": ["Alley touching rear line"],
        "building_gap_ft": ["House to carriage house"],
    },
    sentences={
        "application_date": ["When did you apply? {}."],
        "lot_sqft": ["How large is the lot? {}."],
        "main_homes": ["How many main houses are there? {}."],
        "adus": ["How many ADUs will there be once you finish? {}."],
        "bedrooms": ["How many bedrooms will the carriage house have? {}."],
        "cottage_sqft": ["How much floor area is in the carriage house? {}."],
        "total_floor_sqft": ["What is the floor area of everything on the lot? {}."],
        "covered_sqft": ["How much of the lot do buildings cover? {}."],
        "height_ft": ["How tall is the carriage house? {}."],
        "roof_rise_per_12": ["What is the pitch of its roof? {}."],
        "front_setback_ft": ["How far is it from the front line? {}."],
        "side_setback_average_ft": ["How far is it from the side line, taking the mean? {}."],
        "side_setback_narrowest_ft": ["How near does it get to the side line? {}."],
        "rear_setback_ft": ["How far is it from the rear line? {}."],
        "rear_on_alley": ["Does an alley touch the rear line? {}."],
        "building_gap_ft": ["How much room is there between house and carriage house? {}."],
    },
    cases={
        "environmentally critical area": [
            "Liquefaction and slope hazards (critical area) affect the lot."
        ],
        "shoreline lot": ["The lot lies within 200 ft of the shoreline."],
        "protected tree": ["We will build around a heritage oak that the city protects."],
        "conversion of an existing building": ["This converts a stable that is already there."],
        "through lot": ["The lot goes from one street through to the next."],
        "frequent-transit exception": ["We qualify by being near frequent light rail."],
        "stacked units": ["The carriage house has a flat upstairs and a flat downstairs."],
        "shed or butterfly roof above 32 ft": ["Its butterfly roof tops out above 32 ft."],
        "driveway or parking aisle between the buildings": [
            "You drive between house and carriage house to park."
        ],
        "claim for the 42 ft height limit": ["We believe the 42 ft limit is the right one for us."],
    },
    no_cases=["Do any special situations apply? No, none of them."],
    distractions=[
        "How old is the house? It was finished in {y}.",
        "How tall is the house? {h} ft.",
        "How high is the hedge? {f} ft.",
        "Who can we call? (206) 555-01{c:02d}.",
        "How many bedrooms are in the house? {r}.",
        "How big is the greenhouse? {q} sq ft.",
    ],
    decoys=[
        ("House height above grade", "length"),
        ("Greenhouse size", "area"),
        ("Hedge", "length"),
        ("House bedrooms, now", "count"),
    ],
    vague=[("Clearance", SETBACKS), ("Floor plate", BUILDING_AREAS)],
    titles=["Carriage house questionnaire", "Carriage house at a glance"],
    recap=["Checking a few answers again."],
    applicant="Answers given by {name}, {address}",
    notice="Pretend answers for practice runs only. No real home or person is described.",
)

WORDING = {"train": TRAIN, "validation": VALIDATION, "practice": PRACTICE}
