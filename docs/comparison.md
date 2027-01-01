# Fixed patterns or trained model?

Day 4 compared the two plan readers, counted why they fail, and fixed the commonest cause once.

**The fixed patterns stay the preferred reader for now.** On these pages they are far ahead, and they
gave no false value. They are the reader on the website since day 5. The trained model is not used there.

**29 December 2026:** version 4 also reads [real drawings](real-plan-reading.md).
**28 December 2026:** version 2 leaves out neighbors and limits
([why](baseline.md#version-2-whose-height-is-it)). Every number below stayed the same.

## What was compared

- The same 200 validation PDFs and the same answers. The report names the hash of the answers. Ten PDFs
  are scans, which neither reader can read. The numbers below are for the other 190.
- **This is development data, not a fair test.** The patterns were improved with these pages. On their
  first try they got about 57%. The model never learned from these pages, but its settings were chosen
  on them, and its fix today came after reading the mistakes.
- The practice applications were not used today, and the final test stays closed until day 14.

    python -m evaluation.compare

The full tables are in `evaluation/comparison/comparison.md`, and in `evaluation/comparison/model-1/`
for the model before the fix.

## Why the model failed

One mistake is one field of one PDF without a right result. Trained model 1 made 1,467:

| Cause | Mistakes | Share |
| --- | --- | --- |
| **Label variation: a word that the training pages never had** | **970** | **66.1%** |
| The value of another field was put here | 272 | 18.5% |
| Scan without text | 159 | 10.8% |
| Label variation: known words in a new phrase | 38 | 2.6% |
| The page itself is unclear, such as two different values | 22 | 1.5% |
| Misspelled label | 6 | 0.4% |

No mistake came from a wrong unit, and none from an unrelated number. Values put in the wrong field
mostly follow from the first cause: the words were new, so the model guessed another field.

**Root cause:** the training pages have only 3 to 5 labels and 2 or 3 sentences for each field. The
answers are right. The training words are too few. For example, "Sleeping rooms in the backyard home: 2."
was left out 122 times, because training only says "bedrooms" and "beds".

## The one fix

`training/city_wording.py` adds 32 phrases that five City of Seattle documents use for our fields, such
as "sleeping rooms" and "separation between buildings". Each has its source.

- The training pages, the answers, the settings and the limits are unchanged.
- The patterns do not use the list, so their result is the same.
- The documents were chosen first, and the list was tried once. No phrase was added or removed after
  seeing the score. The list was written after the mistakes were read, so the choice was not blind.
- A test checks that no phrase is the same as a validation phrase.

| 190 PDFs with text | Fixed patterns 1 | Trained model 1 | Trained model 2 |
| --- | --- | --- | --- |
| Right result | 99.8% (3,034 of 3,040) | 57.0% (1,732) | **64.8% (1,971)** |
| Values found | 99.9% (2,674 of 2,676) | 54.5% (1,458) | **63.3% (1,693)** |
| Given values that are right | 100% (2,674 of 2,674) | 98.6% (1,458 of 1,478) | 98.5% (1,693 of 1,719) |
| False values | 0 | 20 | **26** |
| Mistakes from new words, with scans in the total | 2 of 165 | 970 of 1,467 | 687 of 1,228 |

### What got better, and what got worse

| Values found | Model 1 | Model 2 |
| --- | --- | --- |
| ADUs | 81 | 163 |
| Bedrooms | 0 | 76 |
| Narrowest side setback | 0 | 45 |
| Main homes | 129 | 171 |
| Covered area | 9 | 42 |
| Lot size | 35 | 45 |
| **Front setback** | **134** | **84** |
| Building gap | 114 | 112 |
| Cottage size | 169 | 168 |
| Total floor area and height | 0 | 0 |

- The front setback got worse, probably because its sentence says "between", and two of the new
  phrases use that word for the gap between buildings.
- There are six more false values. Most come from "Main residence: … sleeping rooms": the model now
  knows the words, but not that they describe the other house.
- New words are still the commonest cause. Three of the words behind the most mistakes, "land",
  "home" and "boundary", are everyday words that are not in the names from the city documents.

## What each reader is good at

| | Fixed patterns | Trained model |
| --- | --- | --- |
| Good at | Wording that someone wrote a rule for. Knowing limits and the main house. Unclear pages | Finding a value when a familiar word is near it. Showing a score |
| Bad at | Wording that nobody thought of. It fell to 37.6% on the practice pages | New words, and words that also describe something else |
| To improve it | A person adds a rule | More varied training words |
| Time for one PDF | 13 ms | 15 ms |
| Memory of Python objects | 0.4 MB | 0.5 MB, and a 0.7 MB model file |

Time and memory are from one computer (`evaluation/comparison/speed.json`), and leave out the memory of
the PDF library. Most of the time goes to reading the PDF.

## Next

The training pages need many more ways to say each thing, written before looking at any score. Then the
two readers need a fair test on pages that neither was fitted to.
