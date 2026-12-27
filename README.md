# Zonara

[![Tests](https://github.com/rishitkumar8/Zonara/actions/workflows/tests.yml/badge.svg)](https://github.com/rishitkumar8/Zonara/actions/workflows/tests.yml)
[![Live site](https://github.com/rishitkumar8/Zonara/actions/workflows/live-site.yml/badge.svg)](https://github.com/rishitkumar8/Zonara/actions/workflows/live-site.yml)

Draw a backyard cottage on a Seattle lot and see which zoning rules it breaks as you move it. Zonara
shows the change that would fix each problem, and quotes the city rule behind each result.

**Try it:** https://zonara-six.vercel.app. The first change can take about a minute to
check, because the free server sleeps when nobody is using it.

**Status:** stage 4 of 9 is online, and stage 5 has started. The planner and the form for typed numbers
both work. The code around PDF reading is ready, but no AI model is connected yet, so the upload stays hidden.

![The Zonara planner, with a cottage that is too close to the rear lot line](docs/planner.png)

## What it checks

One new detached cottage on a Neighborhood Residential lot that already has a house. Ten rules
cover the number of ADUs, cottage size, density, floor area ratio, height, lot coverage, the front,
side and rear setbacks, and the gap between buildings.

Special cases, such as shoreline lots and protected trees, go to a person before any check runs.

## What is here

| Path | Contents |
| --- | --- |
| `rules/seattle_2026.yaml` | Each rule's limit, code section, quote and source |
| `rules/examples.yaml` | Worked examples at and around each limit |
| `zonara/checks.py` | The ten checks, in plain Python with no AI |
| `zonara/models.py` | The facts a project needs, and the report format |
| `zonara/api.py` | The web API around the checks |
| `zonara/reading.py` | Turns a PDF into page images, and cleans up what the AI reads |
| `zonara/scoring.py` | Scores a reading against the test set |
| `web/app/planner/` | The site plan, the 3D view and the one-click fixes |
| `web/app/numbers/` | The form for typed numbers, and the printable report |
| `web/app/reviewer-notes.json` | How many permits had a comment on each rule, and what reviewers asked for |
| `zonara/limits.py` | Limits how much one visitor can send to the API |
| `web/e2e/` | Browser tests |
| `.github/workflows/` | Runs every test on each change, and checks the live site every three hours |
| `scripts/check_live.py` | The check of the live site |
| `Dockerfile` | Packages the API for hosting |
| `pyproject.toml` | Lets Vercel run the API too |
| `samples/cottage.json` | A made-up project with two mistakes |
| `testset/` | 60 made-up applications as data and PDFs, with known answers |
| `scripts/check_answers.py` | Compares the known answers with the checks |
| `scripts/make_pdfs.py` | Draws the application PDFs |
| `dataset/` | Makes and checks 2,000 applications for training our own plan reader, and more for validation and practice |
| `docs/hosting.md` | Which free hosts could run the API |
| `zonara/plan_schema.py` | What the plan reader looks for, and how each answer is recorded |
| `zonara/pattern_reader.py`, `zonara/prediction.py` | The first plan reader, which uses fixed word patterns, and the format every reader returns |
| `zonara/trained_reader.py`, `zonara/plan_model.json` | The plan reader that we trained ourselves. [Model card](docs/model-card.md) |
| `training/` | Trains that model, and looks for shortcuts in what it learned |
| `evaluation/` | Scores a plan reader against known answers. [How it works and the first results](docs/baseline.md), and [both readers side by side](docs/comparison.md) |
| `docs/real-plans.md` | Where to find three real plans for private checking, and what never to do with them |
| `scripts/save_comments.py` | Saves the city's public reviewer comments without personal details |
| `scripts/count_reviewer_notes.py` | Counts the permits for `reviewer-notes.json` |
| `docs/comment_topics.csv` | What zoning reviewers comment on most |

## Run it

You need Python 3.11 or newer, and Node.js 20.9 or newer for the web demo.

Run the tests, and check a project from the terminal:

    pip install -r requirements.txt
    python -m pytest
    python -m zonara samples/cottage.json
    python scripts/check_answers.py

Run the web tests, which need Node.js 22.18 or newer. The browser tests use the planner and the form
on a desktop and a phone screen, and check accessibility:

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

## Test set

| | Practice | Locked |
| --- | --- | --- |
| Nothing wrong | 5 | 9 |
| Has one or more problems | 10 | 18 |
| Information missing | 2 | 5 |
| Needs a person | 3 | 8 |
| **Total** | **20** | **40** |

The practice applications test the ten checks. The plan reader has its own practice set in
`dataset/`, because these 20 use the same page layouts as the locked ones. The locked ones are for the final accuracy
run, so prompts and code should not be adjusted to fit them. `testset/locked/SHA256SUMS` records
each locked file, and a test fails if one changes. The PDFs come in three layouts: a table, a
letter, and drawings that hold some of the numbers.

If a limit changes, edit it in `rules/seattle_2026.yaml` and run `python scripts/check_answers.py`.
It lists each answer to work out again in `answers.yaml`. The locked applications stay the same.

The answers and the checks have the same author, so they could share a misreading of a rule. The PDFs
are simpler than real plans, so accuracy on them will not show how well Zonara reads real ones.

## Data

Reviewer comments come from Seattle's [Plan Comments dataset](https://catalog.data.gov/dataset/plan-comments).
They date from 2022 to September 2025, before the current rules, so they show which mistakes are
common but not whether a project passes today. The script removes emails, phone numbers and marked
author names. Names written inside a sentence can remain, so the comments are not stored here.

## Limits

Zonara is a portfolio project. It is not affiliated with the City of Seattle, and its results are
not city approval or legal advice. The rules still need a final comparison with the current code,
and the site says so until that is done. Zonara checks the numbers it is given. It does not
check whether they were measured correctly.
