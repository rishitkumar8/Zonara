# Zonara

[![Tests](https://github.com/rishitkumar8/Zonara/actions/workflows/tests.yml/badge.svg)](https://github.com/rishitkumar8/Zonara/actions/workflows/tests.yml)
[![Live site](https://github.com/rishitkumar8/Zonara/actions/workflows/live-site.yml/badge.svg)](https://github.com/rishitkumar8/Zonara/actions/workflows/live-site.yml)

Draw a backyard cottage on a Seattle lot and see which zoning rules it breaks as you move it. Zonara
shows the change that would fix each problem, and quotes the city rule behind each result.

**Try it:** https://zonara-six.vercel.app. After a quiet spell the first check can take a
second or two longer.

**Status:** the planner and the form for typed numbers are online. This code can also read a plan PDF:
it shows each number beside the place it came from, and the user corrects it before any rule is checked.
It can also find a Seattle address and draw the real shape of its lot.

![The Zonara planner, with a cottage that is too close to the rear lot line](docs/planner.png)

## What it checks

One new detached cottage on a Neighborhood Residential lot that already has a house. Ten rules
cover the number of ADUs, cottage size, density, floor area ratio, height, lot coverage, the front,
side and rear setbacks, and the gap between buildings.

Special cases, such as shoreline lots and protected trees, go to a person before any check runs. So do lots on
Queen Anne Boulevard, and corner lots where the city has not confirmed which street is the front. The user has to
tick these two: Zonara does not find them from an address or a PDF.

## What is here

| Path | Contents |
| --- | --- |
| `rules/seattle_2026.yaml` | Each rule's limit, code section, quote and source |
| [`docs/rule-check.md`](docs/rule-check.md) | How the limits were compared with the city's text |
| `rules/examples.yaml` | Worked examples at and around each limit |
| `zonara/checks.py` | The ten checks, in plain Python with no AI |
| `zonara/models.py` | The facts a project needs, and the report format |
| `zonara/api.py` | The web API around the checks |
| `zonara/reading.py` | An earlier way to read plans with a hosted AI model. It is switched off, and the upload does not use it |
| `zonara/scoring.py` | Scores a reading against the test set |
| `web/app/planner/` | The site plan, the 3D view and the one-click fixes |
| `web/app/numbers/` | The form for typed numbers, and the printable report |
| `web/app/plans/` | The PDF upload, and the page where the user reviews and corrects each number |
| `zonara/upload.py` | Checks an uploaded PDF, reads it, and cuts out a picture of each place a number came from |
| `web/app/lots/` | The address search and the map of the lot |
| `zonara/addresses.py`, `zonara/lots.py` | Find an address in the city's list, and the lot under it. [Sources, terms and limits](docs/city-data.md) |
| `zonara/city_map.py`, `zonara/keep.py` | Ask the city's map service, and keep answers for an hour |
| `scripts/check_city_service.py` | Checks the live city service by hand |
| `web/app/reviewer-notes.json` | How many permits had a comment on each rule, and what reviewers asked for |
| `zonara/limits.py` | Limits how much one visitor can send to the API |
| `web/e2e/` | Browser tests |
| `.github/workflows/` | Runs every test on each change, and checks the live site every three hours |
| `scripts/check_live.py` | The check of the live site |
| `Dockerfile` | Packages the API for hosting |
| `pyproject.toml` | Lets Vercel run the API too |
| `samples/cottage.json` | A made-up project with two mistakes |
| `testset/` | 62 made-up applications as data and PDFs, with known answers |
| `scripts/check_answers.py` | Compares the known answers with the checks |
| `scripts/make_pdfs.py` | Draws the application PDFs |
| `scripts/make_test_pdfs.py` | Makes the PDFs for [testing the upload by hand](docs/upload-tests.md) |
| `dataset/` | Makes and checks 2,000 applications for training our own plan reader, and more for validation and practice |
| `zonara/isolated.py`, `zonara/worker.py` | Read each PDF in a process of its own, with memory and time limits. [How it works](docs/pdf-safety.md) |
| `docs/hosting.md` | Which free hosts could run the API |
| `zonara/plan_schema.py` | What the plan reader looks for, and how each answer is recorded |
| `zonara/pattern_reader.py`, `zonara/prediction.py` | The first plan reader, which uses fixed word patterns, and the format every reader returns |
| `zonara/trained_reader.py`, `zonara/plan_model.json` | The plan reader that we trained ourselves. [Model card](docs/model-card.md) |
| `training/` | Trains that model, and looks for shortcuts in what it learned |
| `evaluation/` | Scores a plan reader against known answers. [How it works and the first results](docs/baseline.md), and [both readers side by side](docs/comparison.md) |
| `evaluation/drawings/`, `scripts/score_drawings.py` | Scores the reader on 41 public drawings by architects. [What was found](docs/real-plan-reading.md) |
| `docs/real-plans.md` | Where to find three real plans for private checking, and what never to do with them |
| `scripts/check_real_plans.py` | Compares the reader with your own notes on real plans, on your computer only |
| `scripts/save_comments.py` | Saves the city's public reviewer comments without personal details |
| `scripts/count_reviewer_notes.py` | Counts the permits for `reviewer-notes.json` |
| `docs/comment_topics.csv` | What zoning reviewers comment on most |

## Run it

You need Python 3.12 or newer, and Node.js 20.9 or newer for the web demo.

Run the tests, and check a project from the terminal:

    pip install -r requirements.txt
    python -m pytest
    python -m zonara samples/cottage.json
    python scripts/check_answers.py

Run the web tests, which need Node.js 22.18 or newer. The browser tests use every page on a
desktop and a phone screen, and check accessibility:

    cd web
    npm install
    npm test
    npm run build
    npx playwright install chromium
    npm run test:browser

Run the web demo in two terminals, then open http://localhost:3000:

    python -m uvicorn zonara.api:app

    cd web
    npm install
    npm run dev

The web app expects the API at `http://127.0.0.1:8000`. Set `API_URL` before building to use another
address. The API can also run in Docker:

    docker build -t zonara-api .
    docker run -p 8000:8000 zonara-api

Then open http://localhost:3000/plans to upload a PDF. `python scripts/make_test_pdfs.py test-pdfs`
makes files to try, and [this page](docs/upload-tests.md) says what each one should do.

## Reading a PDF

1. If the PDF is larger than 4 MB, the browser first makes a copy without its pictures, which Zonara cannot
   read anyway. The words, the lines and their places stay the same. [Why](docs/real-plan-reading.md#large-and-long-plans)
2. The browser sends the PDF to the API. The API does not trust the browser: it checks the type, the size
   (4 MB), the pages (20) and the text again.
   Then a separate process opens the PDF, with limits on memory and time. A bad file can only stop that
   process. [How this works, and what it does not protect against](docs/pdf-safety.md).
3. The reader finds 16 values. For each one it keeps the words, the page and the place on the page.
4. The user compares each value with a picture of that place, and changes what is wrong. The page keeps
   showing what Zonara read beside each change.
5. The confirmed numbers go to the ten checks. Code decides pass or fail, never the reader.

The PDF is not saved, and neither are the changes. They are gone when the page is closed or reloaded.

**Which reader:** the one with fixed word patterns, version 4. On the 190 validation PDFs that contain text
it got 99.8% of the fields right with no false values. The model we trained got 64.8% with 26 false values
([comparison](docs/comparison.md)). The patterns were improved on those pages, so that is not a fair test. On
the 20 practice PDFs, which use other words, they found only 39.5% of the values (104 of 263), and 104 of the
105 values they gave were right. Those were scored several times, so they are no longer an unseen test. The choice is one line in `zonara/upload.py`, and the page names the
reader under "How did Zonara read this?". The fixed patterns do not give a confidence, so none is shown.

**Known limits**

- It reads text only, and has no text recognition (OCR) for pictures. A PDF without any text is refused, with a
  suggestion to type the numbers. If only some pages look like scans, the others are read and a warning
  [names the pages](docs/pdf-safety.md#pages-that-are-only-pictures) that were not.
- On 12 real drawings that it had not seen, it gave 8 right values and 2 wrong ones, and found about a quarter
  of the values that are printed. Every value must be checked. [Results](docs/real-plan-reading.md).
- A PDF with more than 20 pages, more than 50,000 letters, or more than 4 MB without its pictures is refused.
  Of 41 public drawings, one is, for its number of letters.
- It can still take a number from the wrong building. It knows common words for a neighbor and for the
  existing building, and shows such a number as "Not clear". Other words can mislead it, so every value
  needs a look from the user.
- It does not measure drawings.

## Finding a lot

```mermaid
flowchart LR
  B[Browser] -->|address| A[Zonara API]
  A -->|search| C[(City of Seattle<br>map service)]
  C -->|addresses, outlines| A
  A -->|list, then one lot| B
  A --- K[(Answers kept<br>for an hour)]
```

Open http://localhost:3000/lots and type an address. The user always picks the match, also when there is only
one. Zonara then asks the city which lot contains that address, joins its pieces and draws the outline to scale.

- The shape is a **tax lot**. It is not a survey, and not the area where someone may build. No zoning rule is
  checked here, and the planner does not use the shape yet.
- It covers Seattle only, and needs the city's service to be up. An address outside the city limits gets a
  message that says so, also when its mail says Seattle.
- The city copies its lots from King County every three months. The page warns when the county's current map
  draws the lot differently, for example after a split.
- An outline can include public street or water, and the page does not point that out yet.
- The automated tests use saved replies. `python scripts/check_city_service.py` checks the live service.

[Where the data comes from, its terms, and how the match works](docs/city-data.md).

## Test set

| | Practice | Locked |
| --- | --- | --- |
| Nothing wrong | 5 | 9 |
| Has one or more problems | 10 | 18 |
| Information missing | 2 | 5 |
| Needs a person | 5 | 8 |
| **Total** | **22** | **40** |

The practice applications test the ten checks. The plan reader has its own practice set in
`dataset/`, because these 22 use the same page layouts as the locked ones. The locked ones are for the final accuracy
run, so prompts and code should not be adjusted to fit them. `testset/locked/SHA256SUMS` records
each locked file, and a test fails if one changes. The PDFs come in three layouts: a table, a
letter, and drawings that hold some of the numbers.

If a limit changes, edit it in `rules/seattle_2026.yaml` and run `python scripts/check_answers.py`.
It lists each answer to work out again in `answers.yaml`. The locked applications stay the same.

The answers and the checks have the same author, so they could share a misreading of a rule. The PDFs
are simpler than real plans, so accuracy on them will not show how well Zonara reads real ones.

## Data

Addresses and lots come from the City of Seattle (Enterprise Data, and Office of Planning and Community
Development). Data provided by permission of King County.

Reviewer comments come from Seattle's [Plan Comments dataset](https://catalog.data.gov/dataset/plan-comments).
They date from 2022 to September 2025, before the current rules, so they show which mistakes are
common but not whether a project passes today. The script removes emails, phone numbers and marked
author names. Names written inside a sentence can remain, so the comments are not stored here.

## Limits

Zonara is a portfolio project. It is not affiliated with the City of Seattle, and its results are
not city approval or legal advice. The ten limits match the ordinance that wrote them, and a search of
194 later ordinances found no change. That does not prove that they are current law: one ordinance is
missing from the city's archive, ordinances after 1 December 2026 are not checked, and nobody has compared
the limits with the city's online code yet ([details](docs/rule-check.md)). Zonara checks the numbers it is given. It does not
check whether they were measured correctly.
