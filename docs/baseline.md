# The baseline plan reader

A reader finds values such as the lot size in a plan PDF. This one uses fixed word patterns and no
training. It is the score that our trained model has to beat. It only reads: it never decides whether
a project meets a rule, and a person must confirm every value.

It is the reader on the website since day 5. The trained reader has its own [model card](model-card.md), and
[comparison.md](comparison.md) puts both side by side.

## Use it

    pip install -r requirements.txt
    python -m dataset.make                          # once, to make the PDFs
    python -m evaluation.score                      # score the 20 practice PDFs
    python -m evaluation.score --split validation   # score while working on a reader

The practice results are in `evaluation/baseline/practice/`:

| File | What it is |
| --- | --- |
| `report.md` | The scores by field and by document, and every mistake |
| `worst-five.md` | The five worst mistakes, explained |
| `results.json` | The same scores for a program to read, with hashes of the reader and the answers |
| `predictions.jsonl` | What the reader returned for each PDF, with its evidence |

To read one PDF in Python: `zonara.pattern_reader.read_pdf(data)`.

## How it works

1. `zonara/pdf_text.py` gets the text of the PDF with the place of every letter (pypdfium2).
2. `zonara/candidates.py` joins lines into sentences and finds everything that looks like a date, area,
   length, roof pitch, count or yes/no. It keeps the words before and after each value, the label
   above, below or beside it, and the title of its table column.
3. `zonara/pattern_reader.py` compares those words with a list of patterns for each field. It drops
   limits ("5 ft min"), other columns ("Allowed", "House today") and other things (the main house, a
   fence, a shed).
   A value of a neighbor, or of the building that is there today, is never the answer. If nothing better
   is found, the field is "ambiguous" and shows that value with its words.
4. `zonara/prediction.py` holds the result. Every reader returns this format, so a trained model can
   replace step 3. The format is saved in `evaluation/prediction_v1.json`.

Each field gets one status:

| Status | Meaning |
| --- | --- |
| found | One value or one range |
| not found | Nothing in the text looks like this field |
| ambiguous | Different values, or a label that fits more than one field. All of them are shown, and none is chosen |
| unsupported | The label is there but its value cannot be read, or the whole PDF cannot be read |

Every value keeps its exact words, page, position and the line around it.

## What the numbers mean

The unit is **one field of one document**: 16 fields in 20 PDFs make 320. Special cases, such as a
shoreline lot, are counted separately.

- **Right result**: the right value, or rightly "not found", or rightly flagged as unclear.
- **Same words and value**: the copied words are the same as the known words on that page. A final
  period does not count.
- **Same value after changing units**: 18'-6", 18.5 ft and 222 in are the same height. The conversions
  are 12 inches to a foot and 43,560 square feet to an acre, in `convert` in `zonara/plan_schema.py`.
  Nothing is rounded.
- **Precision**: of the values the reader gave, how many are right.
- **Recall**: of the values the documents give clearly, how many the reader found.
- **F1**: one number that is only high when precision and recall are both high.
- **Missing fields recognised**: of the fields a document leaves out, how many the reader calls "not
  found". **False values** are those where it gives a value anyway.
- **Unclear fields flagged**: of the conflicting, vague or unreadable fields, how many it flags.

Fields of a PDF that cannot be read count as missed. The report also gives the scores without them.

## Results

| PDFs | Layouts and wording | Values found | Given values that are right |
| --- | --- | --- | --- |
| Training, 1,910 readable | Used to write the patterns | 99.9% of fields right | – |
| Validation, 190 readable, first try | Not seen before | 57.0% of fields right | – |
| Validation, 190 readable, after changes | Used to improve the patterns | 99.8% of fields right | – |
| **Practice, all 20, one try** | **Not used** | **37.6% (99 of 263)** | **99.0% (99 of 100)** |

The practice row is the baseline. The others show why a score on familiar wording means little: the
reader is nearly perfect on wording it was written for, and weak on wording it was not. The first
three rows count special cases as a field.

On practice, the table layout did far better (93 of 131 values) than the interview layout (6 of 132).

## How far to trust the practice score

- The patterns were written from training pages, then widened with what the validation pages showed.
  Commit `ed7f266` froze them. The practice PDFs were scored once, after that. Nothing in the reader
  has changed since.
- The same person wrote the practice wording and the reader, so it is not a fully blind test. One
  pattern matters: "carriage house" was added with "guest house" and "laneway house" as other names
  for a cottage, and the practice PDFs say "carriage house". Without that pattern the reader finds
  72 of 263 values (27.4%), and 72 of the 76 it gives are right. The two results are a fair range.
- Twenty PDFs in two layouts are a small sample.
- All PDFs are made up. Real plans will be harder.

If someone changes the reader after reading the practice mistakes, the new practice score is
development feedback and not a fair test. Write the change in this table:

| Date | Change | Practice score afterwards |
| --- | --- | --- |
| 24 December 2026 | None. This is the first score | 99 of 263 |
| 28 December 2026 | Version 2 of the reader. It leaves out neighbors, the existing building and limits, and knows names such as "little house". It was not written from the practice mistakes | 99 of 263 |
| 29 December 2026 | Version 3, for [real drawings](real-plan-reading.md): sideways text, fractions, labels that are centered. The practice PDFs were scored several times during this work, so this is not a fair test | 104 of 263 |
| 29 December 2026 | Version 4. Versions 2 and 3 together, with no other change | 104 of 263 |

One change was tried and **not kept**, to measure a cause: letting a value stand up to 20 points to
the right of the label above it. It finds 200 of 263 values. That number is development feedback.

## Version 2: whose height is it?

Version 1 read "Cottage height on the property next door: 30 ft" and left out "Top of the little house:
17 ft". It matched "cottage" and "height", did not know "next door", and took every "house" for the main
house. The order and the distance on the page made no difference.

| | Version 1 | Version 2 |
| --- | --- | --- |
| Training, values found | 26,476 of 27,709 | The same |
| Validation, values found | 2,674 of 2,806 | The same |
| Practice, values found | 99 of 263 | The same |

The made-up plans have no neighbors in these words, so these scores only show that nothing got worse. The
rules and their tests in `tests/test_pattern_reader.py` were written together. **They are not independent
evidence** of how often the reader is right on wording that nobody planned for.

Two warnings for the next change:

- The plain word "wall" must not be left out. "Averaged along the wall, the side boundary is 3 ft away" is a
  setback, and a trial lost 75 of them.
- Do not add "neighborhood" to the words for a neighbor. "Neighborhood Residential" is the name of a zone.

**Still wrong.** Before the last rules were added, 12 new wordings were tried that nobody had planned for. Ten
gave a wrong height as "found". Rules now cover seven of the ten. These three are still read as our height:

- "Height of cottage at 1234 Pine St (not this lot): 30 ft"
- "Previous cottage height (demolished): 14 ft"
- "Typical cottage height in Seattle: 24 ft"

Still missed: "At its highest point the new cottage reaches 18 ft", and "Roof peak, detached ADU". A list of
words will never be complete, so the user must compare every value.

## Known limits

- A scan has no text, so nothing can be read from it.
- Numbers in words ("two bedrooms") are not found.
- Only wording that someone added to the patterns is understood.
- A label must be straight above, below or beside its value.
