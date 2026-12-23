"""Score a plan reader on made-up applications with known answers.

    python scripts/score_reader.py                 the 20 practice PDFs
    python scripts/score_reader.py --training 200  the first 200 training PDFs

The 40 locked applications are never read here. They are for one final test.
"""

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from zonara.checks import load_rulebook  # noqa: E402
from zonara.pattern_reader import read_with_patterns  # noqa: E402
from zonara.pdf_text import read_text  # noqa: E402
from zonara.reading import clean  # noqa: E402
from zonara.scoring import score_reading  # noqa: E402

READERS = {"patterns": read_with_patterns}


def applications(training: int | None):
    """Yield the name, the PDF and the true facts of each application."""
    if training:
        folder = ROOT / "data" / "training"
        for line in (folder / "answers.jsonl").read_text(encoding="utf-8").splitlines()[:training]:
            row = json.loads(line)
            yield row["id"], folder / "pdfs" / f"{row['id']}.pdf", row["facts"]
    else:
        folder = ROOT / "testset" / "practice"
        rows = yaml.safe_load((folder / "applications.yaml").read_text(encoding="utf-8"))
        for name, row in rows.items():
            yield name, folder / "pdfs" / f"{name}.pdf", row["facts"]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--reader", choices=READERS, default="patterns")
    parser.add_argument("--training", type=int, metavar="COUNT")
    parser.add_argument("--details", action="store_true", help="show every mistake")
    options = parser.parse_args()

    cases = load_rulebook()["needs_a_person"]
    totals, mistakes, seconds, perfect, count = Counter(), Counter(), [], 0, 0
    for name, path, truth in applications(options.training):
        start = time.perf_counter()
        segments, pages = read_text(path.read_bytes())
        reading = clean(READERS[options.reader](segments), pages, cases)
        seconds.append(time.perf_counter() - start)
        score = score_reading(reading, truth)
        count += 1
        perfect += not score.wrong + score.missed + score.invented
        for kind, facts in score:
            totals[kind] += len(facts)
            if kind != "correct":
                mistakes.update((fact, kind) for fact in facts)
                for fact in facts if options.details else []:
                    read = reading.facts.get(fact)
                    value = read.value if read else reading.special_cases
                    conflict = " (more than one value)" if fact in reading.conflicting else ""
                    print(f"{name}  {kind:8} {fact}: read {value}{conflict}, true {truth.get(fact)}")

    shown = totals["correct"] + totals["wrong"] + totals["missed"]
    print(f"{count} applications, {perfect} read without a mistake")
    print(f"{totals['correct']} of {shown} facts correct ({totals['correct'] / shown:.1%})")
    print(f"{totals['wrong']} wrong, {totals['missed']} missed, {totals['invented']} invented")
    print(f"Slowest PDF: {max(seconds):.2f} seconds")
    for (fact, kind), number in mistakes.most_common(10):
        print(f"  {number:4}  {fact} {kind}")


if __name__ == "__main__":
    main()
