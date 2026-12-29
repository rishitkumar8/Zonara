# Reading the drawings of architects

The first reader was made with made-up letters and tables. Real drawings took too long to read, or gave nothing.
This page explains why, what changed, and how well it works now.

**In short:** 17 of 41 public drawings could be read at first, then 21, and 40 since
[large and long plans](#large-and-long-plans) are accepted. Reading is fast now. It is **not** accurate enough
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

`python scripts/score_drawings.py FOLDER --save` measures it again. The PDFs are not in this repository. Files
over 4 MB first go through the same step as in the browser, so it needs Node.js and `npm ci` in `web/`.

## Results

These results are from before large and long plans were accepted. "Website" uses the limits of that time, 4 MB and
10 pages. "Lifted" ignores the size and page limits, and allows 60 seconds, to see how the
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

## Large and long plans

20 of the 41 plans used to be refused: 14 for their size, 2 for their pages and 4 for both. Vercel's free plan
accepts [at most 4.5 MB](https://vercel.com/docs/functions/limitations) in a request, so the size limit of 4 MB
cannot simply be raised.

Photos and renderings make these files large, and Zonara cannot read pictures. So for a file over 4 MB, the
browser makes a copy in which each picture is one transparent dot (`web/app/plans/shrink.ts`). Nothing else on
the page changes. No plan is larger than 3.2 MB then. The page limit went from 10 to 20, because the longest plan
has 17 pages and the slowest took 5.8 seconds on Vercel, where 10 seconds of processor time are allowed.

| Website, version 4 | Plans read | Right | Wrong | Debatable | Unclear | Missed |
| --- | --- | --- | --- | --- | --- | --- |
| 4 MB and 10 pages, as sent | 21 | 11 | 6 | 1 | 14 | 100 |
| Pictures removed over 4 MB, and 20 pages | 40 | 35 | 8 | 14 | 47 | 42 |

`evaluation/drawings/results-before-larger-plans.json` keeps the results of the first row for comparison.

- **The reader is not more accurate.** More plans reach it. For each of the 40 plans, the values and the warnings
  about scans are the same as for the original file.
- One plan (h093) is still refused, for its 73,000 letters. With that limit lifted it gave one right value and
  four wrong ones.
- The picture beside a value shows the words and lines, without photos. White words on a dark photo could become
  hard to see there. That did not happen in these plans, and the page also shows the words as text.
- A large file that is damaged or needs a password is refused in the browser.
- The library that opens the PDF in the browser is [@cantoo/pdf-lib](https://www.npmjs.com/package/@cantoo/pdf-lib)
  (MIT). It is about 230 KB to download, and only when a file is over 4 MB. It never runs on the server.

## What is still wrong

- A required setback in a table headed only "setback" is shown as the setback of the plan.
- "A roof height that allows it to be used on sites of 30 feet" gave a height of 30 feet.
- "STREET" beside 5'-0" on a sheet with two layouts gave a front setback of 5 feet.
- Dimension lines without words beside them are not read. Most setbacks on site plans are drawn that way.
- Some programs draw letters as lines. The PDF then has no text there, and the page is not refused for it.
- The size of the lot in feet and the number of floors are not among the 16 fields.
- Whose height it is: a neighbor's house, a demolished house or a typical height can still be taken for the cottage.
  This change is not about that.
