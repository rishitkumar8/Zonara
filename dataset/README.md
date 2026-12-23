# Zonara plan dataset

Made-up backyard-cottage applications for training and testing Zonara's plan reader. The reader's job
is to find values on the page. It does not decide whether a project meets a rule.

**Everything here is synthetic.** The people, companies, streets, towns and projects are invented. No
real plan or personal detail was used.

## Make it and check it

From the repository folder, with Python 3.12 or newer:

    pip install -r requirements.txt
    python -m dataset.make        # about 10 seconds
    python -m dataset.validate    # about 30 seconds
    python -m dataset.sample      # ten random applications with their answers, for a person to check

The files go to `data/plans/`, which is not in the repository. They are 50 MB and the same command
always makes the same ones. `manifest.json` records the seed, the counts and a hash of the answers
and PDFs. GitHub makes and checks the whole dataset on every push. After changing the generator on
purpose, run `python -m dataset.make --update-manifest`.

## What each part contains

| Part | Applications | Layouts | Used for |
| --- | --- | --- | --- |
| `train` | 2,000 | cards, compare, notes, email, sheet | Teaching the model |
| `validation` | 200 | leaders, memo | Choosing settings and thresholds |
| `practice` | 20 | matrix, interview | Comparing readers from day to day |
| Final test, in `testset/locked/` | 40 | form, letter, drawings | One final run |

Each part has a folder of PDFs, `answers.jsonl` with one record for each PDF, and `SHA256SUMS`. A
record and its PDF share an ID, such as `TR-0042`, and the PDF carries the ID as its title.

## How the split prevents leaks

The parts are split by layout, and not by picking PDFs at random. A model that only remembers page
positions will do well on `train` and badly on the others.

- No layout is in two parts.
- Each part has its own labels, sentences, headings and notices in `wording.py`.
- `validate.py` compares every document, every project's main sizes, and every line of wording with
  the numbers removed. It fails if anything is in two parts.
- The final test is compared through hashes in `test_fingerprints.json`. A test fails if other code in
  `dataset/` or `zonara/` mentions the locked folder.
- The 20 applications in `testset/practice/` share layouts with the final test. They test the ten
  checks, and must not be used to build or tune a reader.

Invented names, streets and companies are the same in every part. They are not answers.

## What the reader looks for

`zonara/plan_schema.py` is the source, and `schema_v1.json` is the same thing as JSON Schema. The
version number is in every record.

| Field | Type | Unit of the value | Units on the page |
| --- | --- | --- | --- |
| `application_date` | date | | four ways of writing a date |
| `lot_sqft` | area | sq ft | sq ft, acres |
| `cottage_sqft`, `total_floor_sqft`, `covered_sqft` | area | sq ft | sq ft |
| `height_ft` | length | ft | ft, ft and in, in |
| `front_setback_ft`, `rear_setback_ft` | length | ft | ft, ft and in, in |
| `side_setback_average_ft`, `side_setback_narrowest_ft` | length | ft | ft, ft and in, in |
| `building_gap_ft` | length | ft | ft, ft and in, in |
| `roof_rise_per_12` | roof pitch | rise per 12 | 4:12, 4/12, 4 in 12 |
| `main_homes`, `adus`, `bedrooms` | count | | digits |
| `rear_on_alley` | yes or no | | Yes, YES, Y and so on |
| `special_cases` | list | | sentences, such as "a shoreline permit applies" |

These are the facts that the ten existing checks need, so there are more of them than lot size, height
and setbacks. Each field has one state:

| State | Meaning | Saved value |
| --- | --- | --- |
| `stated` | One clear value. It can be written more than once | The value |
| `approximate` | Written as "about" or similar | The value |
| `range` | A lowest and a highest value | `low` and `high` |
| `conflicting` | Different values in different places | None |
| `ambiguous` | It could belong to two or more fields | None. `could_be` lists the fields |
| `illegible` | The field is there, but the value is scribbled over | None |
| `absent` | Not in the document | None |

Which states can occur depends on the field:

| Fields | Can be absent, repeated, conflicting or illegible | Can be approximate or a range | Can be ambiguous |
| --- | --- | --- | --- |
| Areas of the cottage, all buildings and coverage | Yes | Yes | Yes, with each other |
| The four setbacks | Yes | Yes | Yes, with each other |
| Lot area, cottage height, gap between buildings | Yes | Yes | No |
| Homes, ADUs, bedrooms | Yes | No | No |
| Date, roof pitch, alley | Yes, but not conflicting | No | No |
| Special cases | Absent only | No | No |

Each place that gives a value is a mention. It keeps the exact words, the unit that was written, the
converted value, the page, and a box around the words in PDF points from the bottom left. So a
conversion can always be compared with the page.

## What makes some of them hard

Most fields can be missing. Documents also have repeated values, approximate values, ranges, conflicts,
ambiguous labels, scribbled-out values, misspelled labels and competing numbers, such as the height
of the main house. About 5% are noisy, slightly turned pictures with no text to copy, like a poor scan.
`conditions` in each record lists what applies, and `manifest.json` has the counts. Fonts, page sizes,
page counts, table styles, headers, order and text sizes also vary.

## Limits

- **A good score here does not show that a reader works on real plans.** The same person wrote every
  layout and phrase, and real drawings are denser and less tidy. Test on real plans before making
  any claim about them.
- The final test uses only three simple layouts, so it is probably easier than real plans too.
- The numbers are random. Many projects break the rules or look odd, so the data says nothing about
  what people really build.
- Counts are always digits, never words such as "two". There is no handwriting, no metric unit and
  no language other than English.
- The scans have no text. A reader that works on text can only say that it cannot read them.
- The scans can differ slightly with another version of the Pillow library, so the manifest's PDF
  hash leaves them out.
- The invented streets were compared with Seattle's building permit records on 23 December 2026, and
  none appeared. An invented name could still match a real person by chance.
