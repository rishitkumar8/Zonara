# Zonara

Zonara finds zoning mistakes in a Seattle backyard-cottage application before it goes to the city,
and shows the exact rule behind each result.

**Status:** stage 3 of 9. The ten checks work from the terminal, and there is a test set of 60
made-up applications. A web demo comes next.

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
| `samples/cottage.json` | A made-up project with two mistakes |
| `testset/` | 60 made-up applications as data and PDFs, with known answers |
| `scripts/check_answers.py` | Compares the known answers with the checks |
| `scripts/make_pdfs.py` | Draws the application PDFs |
| `scripts/save_comments.py` | Saves the city's public reviewer comments without personal details |
| `docs/comment_topics.csv` | What zoning reviewers comment on most |

## Run it

    pip install -r requirements.txt
    python -m pytest
    python -m zonara samples/cottage.json
    python scripts/check_answers.py
    python scripts/save_comments.py

## Test set

| | Practice | Locked |
| --- | --- | --- |
| Nothing wrong | 5 | 9 |
| Has one or more problems | 10 | 18 |
| Information missing | 2 | 5 |
| Needs a person | 3 | 8 |
| **Total** | **20** | **40** |

The practice applications are for use while building. The locked ones are for the final accuracy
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
and each result says so until that is done. Zonara checks the numbers it is given. It does not
check whether they were measured correctly.
