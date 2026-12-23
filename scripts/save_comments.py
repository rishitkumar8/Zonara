"""Save Seattle's public plan-review comments, with personal details removed.

Usage: python scripts/save_comments.py [already_downloaded.csv]

Writes data/comments_clean.csv (kept out of Git) and docs/comment_topics.csv.
"""

import csv
import re
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

URL = "https://cos-data.seattle.gov/resource/e285-aq8h.csv?$limit=100000&$order=:id"
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "comments_raw.csv"
CLEAN = ROOT / "data" / "comments_clean.csv"
TOPICS = ROOT / "docs" / "comment_topics.csv"

# Document titles and links are left out because they can contain or lead to names.
KEEP = ["permitnum", "commentsubject", "reviewtype", "reviewcycle", "documentdate", "comment"]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"\(?\b\d{3}\)?[-. ]\s?\d{3}[-. ]\d{4}\b")
AUTHOR = re.compile(r"Author:.*?(?=Layer:|\n|$)")


def clean_text(text: str) -> str:
    text = EMAIL.sub("[email removed]", text)
    text = PHONE.sub("[phone removed]", text)
    return AUTHOR.sub("Author: [name removed] ", text)


def clean_row(row: dict) -> dict:
    return {field: clean_text(row[field] or "") for field in KEEP}


def topic_counts(rows: list[dict]) -> list[tuple[str, int, int]]:
    """Zoning topics as (topic, comments, permits), most common first."""
    comments, permits = defaultdict(int), defaultdict(set)
    for row in rows:
        if row["reviewtype"] == "Zoning":
            topic = row["commentsubject"].strip() or "(no topic)"
            comments[topic] += 1
            permits[topic].add(row["permitnum"])
    counts = [(topic, n, len(permits[topic])) for topic, n in comments.items()]
    return sorted(counts, key=lambda c: (-c[1], c[0]))


def main() -> None:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else RAW
    CLEAN.parent.mkdir(exist_ok=True)
    if len(sys.argv) == 1:
        urllib.request.urlretrieve(URL, RAW)
    with source.open(encoding="utf-8", newline="") as f:
        rows = [clean_row(row) for row in csv.DictReader(f)]
    with CLEAN.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, KEEP)
        writer.writeheader()
        writer.writerows(rows)
    with TOPICS.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["topic", "comments", "permits"])
        writer.writerows(c for c in topic_counts(rows) if c[1] >= 5)
    print(f"Saved {len(rows):,} comments to {CLEAN.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
