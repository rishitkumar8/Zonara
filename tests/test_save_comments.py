import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from save_comments import clean_row, clean_text, topic_counts  # noqa: E402


def test_personal_details_are_removed():
    text = "Author: Jane Doe Layer: Review. Email jane.doe@example.gov or call (206) 555-0100."
    cleaned = clean_text(text)
    assert "Jane" not in cleaned and "jane" not in cleaned and "555" not in cleaned
    assert "Layer: Review." in cleaned


def test_measurements_and_code_sections_are_kept():
    text = "SMC 23.44.010: lot coverage is 1,250.5 sq ft on a 5000 sq ft lot."
    assert clean_text(text) == text


def test_titles_and_links_are_dropped():
    fields = ["permitnum", "commentsubject", "reviewtype", "reviewcycle", "documentdate", "comment"]
    row = dict.fromkeys(fields, "x") | {"documenttitle": "Cycle1 + DoeJ", "url": "https://example.gov"}
    assert set(clean_row(row)) == set(fields)


def test_topics_count_comments_and_permits():
    def row(permit, topic, kind="Zoning"):
        return {"permitnum": permit, "commentsubject": topic, "reviewtype": kind}

    rows = [row("1", "Height"), row("1", "Height"), row("2", "Height"), row("2", "Yard"), row("3", "Yard", "Tree")]
    assert topic_counts(rows) == [("Height", 3, 2), ("Yard", 1, 1)]
