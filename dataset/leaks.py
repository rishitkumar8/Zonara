"""Fingerprints that show whether a document, a project or a line of a form is in two splits.

The final test is only compared through dataset/test_fingerprints.json, which holds hashes. So the
code for training and for daily work never opens the locked files. That file was made once with:

    python -m dataset.leaks
"""

import hashlib
import json
import re
from pathlib import Path

import pypdfium2 as pdfium

from .wording import FIRMS, STREETS, TOWNS

TEST_FINGERPRINTS = Path(__file__).parent / "test_fingerprints.json"

INVENTED_NAMES = re.compile("|".join(map(re.escape, [*FIRMS, *STREETS, *TOWNS])))
UNIT_WORDS = re.compile(
    r"\b(?:sq|sf|ft|square|feet|in|inches|acres?|ac|to|about|approx|roughly)\b", re.IGNORECASE
)
KEY_FACTS = ("lot_sqft", "cottage_sqft", "total_floor_sqft", "covered_sqft", "height_ft")


def page_texts(path: Path) -> list[str]:
    pdf = pdfium.PdfDocument(path.read_bytes())
    try:
        return [pdf[index].get_textpage().get_text_range() for index in range(len(pdf))]
    finally:
        pdf.close()


def line_patterns(texts: list[str]) -> set[str]:
    """Each line without its numbers and invented names. Lines under three words are too common
    to show anything, such as "Page 1" or "900 to 950 sq ft"."""
    patterns = set()
    for text in texts:
        for line in text.splitlines():
            line = INVENTED_NAMES.sub("@", line)
            line = " ".join(re.sub(r"[\d.,/'\":±~²-]+", " # ", line).lower().split())
            if len(re.findall(r"[a-z]{2,}", UNIT_WORDS.sub("", line))) >= 3:
                patterns.add(line)
    return patterns


def fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def document_key(texts: list[str]) -> str:
    return fingerprint(" ".join(" ".join(texts).split()).lower())


def project_key(facts: dict) -> str | None:
    """The main sizes of a project. With fewer than three of them, two projects can match by
    chance."""
    known = [f"{name}={float(facts[name]):g}" for name in KEY_FACTS if facts.get(name) is not None]
    return fingerprint(" ".join(known)) if len(known) >= 3 else None


def main() -> None:
    import yaml

    from .layouts import TEST_FAMILIES

    folders = [
        TEST_FINGERPRINTS.parent.parent / "testset" / name for name in ("practice", "locked")
    ]
    documents, projects, lines = set(), set(), set()
    for folder in folders:
        applications = yaml.safe_load((folder / "applications.yaml").read_text(encoding="utf-8"))
        projects |= {project_key(app["facts"]) for app in applications.values()} - {None}
        for path in sorted((folder / "pdfs").glob("*.pdf")):
            texts = page_texts(path)
            documents.add(document_key(texts))
            lines |= {fingerprint(line) for line in line_patterns(texts)}
    content = {
        "layouts": TEST_FAMILIES,
        "documents": sorted(documents),
        "projects": sorted(projects),
        "lines": sorted(lines),
    }
    TEST_FINGERPRINTS.write_text(json.dumps(content, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
