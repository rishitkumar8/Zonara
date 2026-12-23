# Zonara

Zonara finds zoning mistakes in a Seattle backyard-cottage application before it goes to the city,
and shows the exact rule behind each result.

**Status:** stage 2 of 9. The ten checks work from the terminal. A test set and a web demo come next.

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
| `scripts/save_comments.py` | Saves the city's public reviewer comments without personal details |
| `docs/comment_topics.csv` | What zoning reviewers comment on most |

## Run it

    pip install -r requirements.txt
    python -m pytest
    python -m zonara samples/cottage.json
    python scripts/save_comments.py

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
