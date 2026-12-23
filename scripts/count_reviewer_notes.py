"""Count how many permits had a zoning comment that mentions each rule.

Run scripts/save_comments.py first. This updates the counts in web/app/reviewer-notes.json.
The tips there were written by hand after reading samples of the comments. A mention is not
always a mistake: some comments only ask for a missing number or drawing.
"""

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMENTS = ROOT / "data" / "comments_clean.csv"
NOTES = ROOT / "web" / "app" / "reviewer-notes.json"

MENTIONS = {
    "lot_coverage": r"lot coverage",
    "cottage_size": r"gross floor area",
    "floor_area_ratio": r"floor area ratio|(?-i:\bFAR\b)|chargeable floor area",  # not the word "far"
    "height": r"\bheight\b",
    "front_setback": r"front (?:yard|setback)",
    "side_setback": r"side (?:yard|setback)",
    "rear_setback": r"rear (?:yard|setback)",
    "building_gap": r"separation between|separation of structures|eave[- ]to[- ]eave",
}


def permits_mentioning(rows: list[dict]) -> dict[str, int]:
    """Count each permit once per rule. `rows` are zoning comments."""
    counts = {}
    for rule_id, pattern in MENTIONS.items():
        find = re.compile(pattern, re.IGNORECASE)
        counts[rule_id] = len(
            {
                row["permitnum"]
                for row in rows
                if find.search(row["commentsubject"]) or find.search(row["comment"])
            }
        )
    return counts


def main() -> None:
    with COMMENTS.open(encoding="utf-8", newline="") as f:
        everything = list(csv.DictReader(f))
    zoning = [row for row in everything if row["reviewtype"] == "Zoning"]

    notes = json.loads(NOTES.read_text(encoding="utf-8"))
    notes["total_comments"] = len(zoning)
    notes["total_permits"] = len({row["permitnum"] for row in zoning})
    for rule_id, permits in permits_mentioning(zoning).items():
        notes["rules"][rule_id]["permits"] = permits
    NOTES.write_text(json.dumps(notes, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({rule: note["permits"] for rule, note in notes["rules"].items()}, indent=2))


if __name__ == "__main__":
    main()
