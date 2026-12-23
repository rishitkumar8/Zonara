import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from count_reviewer_notes import MENTIONS, NOTES, permits_mentioning  # noqa: E402

from zonara.checks import CHECKS  # noqa: E402


def row(permit, subject, comment=""):
    return {"permitnum": permit, "commentsubject": subject, "comment": comment}


def test_each_permit_is_counted_once_per_rule():
    counts = permits_mentioning(
        [
            row("1", "Lot Coverage"),
            row("1", "Zoning", "The lot coverage is wrong."),
            row("2", "Zoning", "Show lot coverage and the rear yard."),
            row("3", "Zoning", "The house is far from the street."),
            row("4", "FAR"),
        ]
    )
    assert counts["lot_coverage"] == 2
    assert counts["rear_setback"] == 1
    assert counts["floor_area_ratio"] == 1


def test_notes_match_the_rules_they_describe():
    notes = json.loads(NOTES.read_text(encoding="utf-8"))["rules"]
    assert set(notes) == set(MENTIONS) <= set(CHECKS)
    assert all(note["permits"] > 0 and note["tip"] for note in notes.values())
