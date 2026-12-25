# Model card: trained model 1

A small model that says which value in a plan PDF belongs to which field, such as "15 ft" to the rear
setback. We trained it ourselves on made-up applications. It calls no outside AI service.

**It is not ready for homeowners, and it is not connected to the website.** On wording it has never
seen, it finds about half of the values. It is weaker than the fixed patterns on validation.

## What it is for

- **For:** suggesting values from a plan's text, with the words they came from, for a person to confirm.
- **Not for:** deciding whether a project meets a rule. `zonara/checks.py` does that, with no AI. The
  model never sees a zoning limit as a rule.
- **Not for:** scans, handwriting, or real plans without testing on real plans first.

## How it reads a plan

1. `zonara/pdf_text.py` gets the text and the place of every letter.
2. `zonara/candidates.py` finds everything that looks like a date, area, length, pitch, count or yes/no.
3. **The model scores each of those values for each field, or as "not an answer".** This is the only
   learned step.
4. The same code as the fixed patterns joins the mentions: two different values become "ambiguous".

**What goes in**, for one value: its kind, the label above, below or beside it, the words before and
after it, the title of its table column, and the other words of the sentence. **What does not go in:**
the number itself, its size, its place on the page, the page number, the layout or the file name. A
test checks this. Common words such as "was" and "the" are left out.

Position is only used to find which label is next to a value. If a label is far from its value, or in
an order that `candidates.py` does not expect, the model gets the wrong words.

**What comes out** is the same `Prediction` as the day 2 reader (`evaluation/prediction_v1.json`), with
the exact words, page, place and surrounding line. There is one new optional part, `score`.

- One field scores 0.5 or more: the value is given.
- No field does, but fields together beat "not an answer": it is "ambiguous", with each field that
  scores 0.2 or more.
- Otherwise the value is left out.

**The score is not a chance of being right.** It is the weakest score among the mentions used. On
validation, values that scored 0.6 to 0.7 were right as often as those above 0.9, and one repeated
mistake scores 0.78.

Special cases, such as a shoreline lot, are sentences and not values. They still use the day 2
patterns.

## The model

Multinomial logistic regression: each word has a weight for each field, and the weights are added up.
Features are single words, pairs of words, the nearest word on each side, four-letter parts of words,
and the column title. It was chosen because:

- there are 64,557 examples, but only about 1,900 different ones, which is too few for a large model;
- it trains on an ordinary computer in about a minute, for free;
- anyone can look up which words led to an answer;
- the saved model is a text file of 0.7 MB. It runs in plain Python and cannot contain code.

## Training

| | |
| --- | --- |
| Data | `data/plans/train`: 2,000 made-up applications in 5 layouts |
| Used | 1,910. The other 90 are scans without text |
| Settings chosen on | `data/plans/validation`: 190 readable applications in 2 other layouts |
| Not used | The 20 practice applications and the final test |
| Learning | 300 steps of Adam over all examples, seed 2027 |
| Tried | 12 combinations of strength and hidden words, with 8 limits each. See `evaluation/trained/choices.json` |
| Chosen | strength 0.0003, 80% of words hidden while learning, limits 0.5 and 0.2 |

The choice was the most right results minus false values. Early stopping is not needed, because the
error of this kind of model has a single lowest point.

A vague label, such as "Setback", is shared between the fields it could mean. A phrase that appears 100
times counts 10 times as much as one that appears once. The model stops with an error if a known answer
does not match exactly one value in its PDF, or if a file has changed.

Each field has 1,742 to 1,788 examples, so no field is rare. What is rare is variety: each field has
only 3 to 5 labels and 2 or 3 sentences in the training part. Only 109 examples have a vague label, and
132 have a scribbled-out value.

### Do it again

    pip install -r requirements.txt
    python -m dataset.make                  # once, to make the PDFs
    python -m training.train --check        # train with the saved settings, and compare
    python -m training.train                # choose the settings again, and save the model
    python -m training.diagnose             # look for shortcuts
    python -m evaluation.score --reader trained --split validation

GitHub trains the model again on every push and fails if any weight differs by more than 0.01.
`zonara/plan_model.json` records the data, seed, settings and versions.

### Use it

    from zonara.trained_reader import read_pdf
    prediction = read_pdf(Path("plan.pdf").read_bytes())

This loads the saved model once. It never trains.

## Results

One field of one application is one result. These are the 190 validation applications with text.

| | Trained model 1 | Fixed patterns, final |
| --- | --- | --- |
| Right result | 57.0% (1,732 of 3,040) | 99.8% (3,034 of 3,040) |
| Values found | 54.5% (1,458 of 2,676) | 99.9% (2,674 of 2,676) |
| Given values that are right | 98.6% (1,458 of 1,478) | 100% (2,674 of 2,674) |
| Missing fields recognised | 78.8% (252 of 320) | 99.7% (319 of 320) |
| Said ambiguous | 642 | 33 |

The full reports are in `evaluation/trained/validation/` and `evaluation/baseline/validation/`.

**This comparison is not fair to the model.** The patterns were rewritten on day 2 after reading these
same validation pages, so 99.8% shows wording they were fixed for. On their first try, before that, they
got 57.0%. That number counted special cases as a field, so it is only roughly comparable. The model
never learned from validation words, but its settings were chosen there, so its number is a little too
high as well.

**A fair comparison needs pages that neither reader was fitted to.** The practice applications are the
closest we have, and they are for day 4. The final test stays closed until **day 14**.

### By field

| Found well (over 90%) | Partly | Hardly ever |
| --- | --- | --- |
| Date, cottage size, roof pitch, rear setback, alley | Homes, ADUs, front setback, average side setback, building gap, lot size | Bedrooms, height, total floor area, covered area, narrowest side setback |

### Examples

| On the page | Right answer | Model |
| --- | --- | --- |
| Clear of back boundary … 1.0 ft | Rear setback | Right. It knew "back" |
| Size of backyard home … 608 SF | Cottage size | Right |
| Roof angle (rise in 12) … 2/12 | Roof pitch | Right. A pitch has only one possible field |
| Side boundary at nearest … 3'-0" | Narrowest side setback | Unsure. It never saw "nearest" |
| Sleeping rooms in the backyard home: 2. | Bedrooms | Missed. It never saw "sleeping rooms" |
| All floors, all buildings … 2,622 sq. ft. | Total floor area | **Wrong:** covered area. In training, "all" is mostly in "footprint of all structures" |
| Counting this one, accessory dwellings will number 2. | ADUs | **Wrong:** main homes, score 0.78. In training, "number" is mostly in "number of principal houses" |

## Did it learn shortcuts?

`evaluation/trained/diagnosis.md` has the full tables.

- **It knows the training wording by heart:** 99.6% right on training, 57.0% on validation. The gap is
  the main weakness. It learns words, not meanings.
- **New wording in the training layouts:** when some training wordings are hidden, it places 78.0% of
  those values correctly.
- **With no words at all**, only the kind of value, it gets 27.0%. Dates, pitches and alleys have one
  possible field each, so they are easier than they look.
- **A shortcut was found and removed.** The first version used filler words, such as "was" for a date,
  because the training pages say "was submitted on". Leaving out filler words lowered the validation
  score from 60.3% to 57.0%, cut false values from 67 to 20, and raised the score on hidden training
  wordings from 75.3% to 78.0%. By our own rule for choosing settings, the first version scored
  slightly higher. We kept the second, because its reasons make sense.
- **Validation is small in one way:** it has only 3 wordings for each field. One wording can move a
  field by a third, so small differences between settings mean little.

## Limits

- **Everything is made up.** One author wrote every phrase, and real plans are denser and less tidy. No
  number here says how well it reads real plans.
- It fails on words it has not seen. More varied training wording should help more than a larger model.
- Steps 1, 2 and 4 are shared with the day 2 reader, and were also improved with the validation pages.
- It cannot read scans, numbers written as words, or languages other than English.

## Privacy and safety

- The training data has invented people, streets and companies. No real plan was used.
- The saved model holds words and weights, and no document. It is checked when it loads.
- PDFs are read on our own server, and nothing is sent elsewhere. The size, page and text limits of
  `pdf_text.py` apply. A PDF is not yet opened in a separate process. That is planned for day 6.
