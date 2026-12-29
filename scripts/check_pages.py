"""Show how Zonara sees each page of a PDF on your own computer: text, or only a picture?

    python scripts/check_pages.py path/to/plan.pdf

Prints only counts, and no words or file name, so the output of a private plan can be shared.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pypdfium2 as pdfium  # noqa: E402

from zonara.upload import Refused, _check_inside, check_file  # noqa: E402


def main(path: str) -> int:
    data = Path(path).read_bytes()
    try:
        check_file(data)
        states = _check_inside(data)
    except Refused as error:
        print(f"Refused: {error.message}")
        return 1
    pdf = pdfium.PdfDocument(data)
    print("page  state        letters")
    for number, (page, state) in enumerate(zip(pdf, states, strict=True), start=1):
        letters = len("".join(page.get_textpage().get_text_range().split()))
        print(f"{number:4}  {state.value:11}  {letters:7}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
