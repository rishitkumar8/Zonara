# Zonara

Zonara finds zoning mistakes in a Seattle backyard-cottage application before it goes to the city,
and shows the exact rule behind each result.

**Status:** stage 1 of 9. The rules and worked examples are recorded. The checker itself comes next.

## What it will check

One new detached cottage on a Neighborhood Residential lot that already has a house. Ten rules
cover the number of ADUs, cottage size, density, floor area ratio, height, lot coverage, the front,
side and rear setbacks, and the gap between buildings.

Special cases, such as shoreline lots and protected trees, will go to a person.

## What is here

| Path | Contents |
| --- | --- |
| `rules/seattle_2026.yaml` | Each rule's limit, code section, quote and source |
| `rules/examples.yaml` | Worked examples at and around each limit |
| `scripts/save_comments.py` | Saves the city's public reviewer comments without personal details |
| `docs/comment_topics.csv` | What zoning reviewers comment on most |

## Run it

    pip install -r requirements.txt
    python -m pytest
    python scripts/save_comments.py

## Data

Reviewer comments come from Seattle's [Plan Comments dataset](https://catalog.data.gov/dataset/plan-comments).
They date from 2022 to September 2025, before the current rules, so they show which mistakes are
common but not whether a project passes today. The script removes emails, phone numbers and marked
author names. Names written inside a sentence can remain, so the comments are not stored here.

## Limits

Zonara is a portfolio project. It is not affiliated with the City of Seattle, and its results are
not city approval or legal advice. The rules still need a final comparison with the current code.
