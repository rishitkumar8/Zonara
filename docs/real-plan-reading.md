# Reading the drawings of architects

The first reader was made with made-up letters and tables. Real drawings took too long to read, or gave nothing.
This page explains why, what changed, and how well it works now.

**In short:** 17 of 41 public drawings could be read before, and 21 can be read now. The other 20 are over the
limits of 4 MB and 10 pages. Reading is fast now. It is **not** accurate enough
to use a value without checking it.

## Why it was slow

1. Architects often store a sheet turned by 90 degrees, with a note to turn it on the screen. The reader
   expected every line of text to run from left to right. On a turned sheet, each letter became a
   line of its own. One plan gave 7,562 pieces of text, and 7,457 of them were one letter.
2. The next step compared every piece with every other piece, to find rows, columns and labels. That plan
   needed 34.5 million comparisons, and more than the 10 seconds of processor time that a PDF gets.

Memory was never the problem: 162 MB at most, of the 400 MB that are allowed.

The pieces were also wrong, so even with more time nothing could be found in them.

## What changed

| Part | Change |
| --- | --- |
| `zonara/pdf_text.py` | Letters are joined along the direction in which they are written. The PDF library gives the angle of each letter. Positions are turned back for the frame around a value |
| `zonara/pdf_text.py`, `Rows` | Text is sorted into bands by height, so each piece is compared only with its neighbors. The result is the same as comparing everything, and a test checks that |
| `zonara/pdf_text.py` | A small 1 above a small 4 is read as 1/4. A page where most letters have no readable codes gets a warning, and a PDF with only such pages is refused as "no text" ([details](pdf-safety.md)) |
| `zonara/plan_schema.py` | 7 1/4", 7-1/4", 7¼" and curly quote marks. Before, 19'-11 7/16" was read as 19 feet |
| `zonara/candidates.py` | A label may line up with the middle or right side of its value. 1/4" = 1'-0" is a scale. Text far away on the sheet is not a label |
| `zonara/drawing_details.py` | Leaves out values that say they are something else: required or allowed sizes, instructions, beams, doors, air gaps, "Level 1", garages, average grade, and what is marked (E) for existing |

The limits, the separate process, and the reply for a refused PDF are the same as before. Nothing was added
that costs money, and there is no new dependency. Text recognition from pictures (OCR) was not added.

The trained model reads its text the same way as before, so it did not have to be trained again.
`python -m training.train --check` still gives the same model.

## How it was measured

`evaluation/drawings/truth.json` has 41 public plans with their addresses and the values that a person can
read on them. 38 were sent to the City of Seattle for its gallery of backyard cottages. Three are from two cities
in California.

| Set | Use |
| --- | --- |
| First 15 | Used to find the problem and to build the fix |
| Second 14 | Unseen on the first try. The result was poor (8 right, 9 wrong), so its mistakes were corrected, and it became development data |
| **Third 12** | **Unseen.** Drawn by lot, and its true values were written down after the last change to the rules (commit `db6ba4d`) and before the first run. Nothing was changed afterwards |

Only the third set says something about new plans. It has 12 plans, from the same city and year as most of the
others. The true values were written down by the author of the reader, and no second person has checked them.

`python scripts/score_drawings.py FOLDER --save` measures it again. The PDFs are not in this repository.

## Results

"Website" uses the real limits. "Lifted" ignores the size and page limits, and allows 60 seconds, to see how the
reading itself works.

| Set | Limits | Plans read, before → after | Right values | Wrong values | Debatable |
| --- | --- | --- | --- | --- | --- |
| First 15 | website | 5 → 7 | 1 → 5 | 0 → 2 | 2 → 0 |
| First 15 | lifted | 12 → 15 | 5 → 19 | 4 → 3 | 5 → 5 |
| Second 14, first try | lifted | 13 → 13 | 7 → 8 | 8 → 9 | 4 → 3 |
| Second 14, corrected | website | 8 → 9 | 4 → 6 | 7 → 3 | 1 → 0 |
| Second 14, corrected | lifted | 13 → 13 | 7 → 9 | 8 → 3 | 4 → 3 |
| **Third 12** | website | 4 → 5 | 0 → 1 | 0 → 1 | 0 → 1 |
| **Third 12** | **lifted** | 12 → 12 | **4 → 8** | **2 → 2** | 3 → 6 |

- On the third set, 8 of the 31 values that are clearly printed were found. 12 more were shown as unclear, for the
  user to choose. 11 were missed without a word.
- "Debatable" is, for example, the date of a drawing given as the date of the application.
- The slowest plan takes 5.1 seconds. Before, three plans took more than 60.

## Together with the changes for heights and scans

The table above is for version 3 of the patterns. Version 4 also has the rules for neighbors and limits from
version 2, and two corrections that were found when they were joined. Lifted limits, right and wrong:

| Set | Version 3 | Version 4 |
| --- | --- | --- |
| First 15 | 19 and 3 | 18 and 3 |
| Second 14, corrected | 9 and 3 | 9 and 3 |
| Third 12 | 8 and 2 | 8 and 2 |

- **One right value was lost.** One plan calls its own height "MAXIMUM BUILDING HEIGHT". Version 2 leaves out
  that label, because it mostly names what the rules allow. The height is now "not found".
- 19'-5 without the mark for inches was read as 19 feet, because a fraction was drawn separately. Such a value is
  now left out.
- A label that ends in "option A" was taken for a sentence that was cut off, so only option B was left as the
  height. Now both are shown.

Both corrections were made after the third set was scored, and did not change its result.

## What is still wrong

- **20 of the 41 plans are refused** before they are read, because of their size or number of pages.
  Vercel accepts at most 4.5 MB, so the size limit cannot simply be raised.
- A required setback in a table headed only "setback" is shown as the setback of the plan.
- "A roof height that allows it to be used on sites of 30 feet" gave a height of 30 feet.
- "STREET" beside 5'-0" on a sheet with two layouts gave a front setback of 5 feet.
- Dimension lines without words beside them are not read. Most setbacks on site plans are drawn that way.
- Some programs draw letters as lines. The PDF then has no text there, and the page is not refused for it.
- The size of the lot in feet and the number of floors are not among the 16 fields.
- Whose height it is: a neighbor's house, a demolished house or a typical height can still be taken for the cottage.
  This change is not about that.
