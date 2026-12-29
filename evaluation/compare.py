"""Compare the two plan readers on the same PDFs and answers, and count the causes of mistakes.

    python -m evaluation.compare            # writes evaluation/comparison/
    python -m evaluation.compare --speed    # also measures time and memory on this computer

It uses the validation part, which is development data: the patterns were improved with these pages
and the settings of the model were chosen on them. It cannot open the practice part or the final
test. docs/comparison.md explains the result.
"""

import argparse
import json
import platform
import tracemalloc
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
from time import perf_counter

from training.examples import Plan, load_plans
from zonara import pattern_reader, trained_reader
from zonara.candidates import Candidate, find_candidates
from zonara.plan_schema import FIELDS, State
from zonara.prediction import Prediction
from zonara.trained_reader import NO_VALUE, NOT_AN_ANSWER, Clue, clue_for, decide, load_model

from .score import (
    CHOSE,
    DATA,
    GOOD,
    HARM,
    HAS_ANSWER,
    INVENTED,
    MISSED,
    READERS,
    ROOT,
    WRONG,
    Row,
    percent,
    ratio,
    score,
    table,
)

SPLIT = "validation"
OUT = ROOT / "evaluation" / "comparison"

# Why a field has no right result. The first one that fits is counted.
SCAN = "scan without text"
UNCLEAR_PAGE = "the page itself is unclear"
SPELLING = "misspelled label"
NEW_WORDS = "label variation: a word that the training pages never had"
NEW_ORDER = "label variation: known words in a new phrase"
FAMILIAR = "a phrase from training, still wrong"
TAKEN = "value of another field put here"
UNRELATED = "unrelated number put here"
NO_VALUE_BESIDE = "a label with no value beside it"
CAUSES = (
    SCAN, UNCLEAR_PAGE, SPELLING, NEW_WORDS, NEW_ORDER, FAMILIAR, TAKEN, UNRELATED, NO_VALUE_BESIDE,
)  # fmt: skip

Decide = Callable[[Candidate], tuple[list[str], bool]]


@dataclass(frozen=True)
class Value:
    """One value on a page: the field it belongs to, and the fields a reader puts it in."""

    candidate: Candidate
    truth: tuple[str, ...]
    said: list[str]
    sure: bool  # False if the reader calls the value ambiguous

    @property
    def right(self) -> bool:
        return self.sure and self.said == list(self.truth)


@dataclass(frozen=True)
class Known:
    """The words of the training pages. The city's words are not here, so that the causes mean the
    same for every version of the model."""

    phrases: frozenset[Clue]
    words: frozenset[str]


def near(clue: Clue) -> tuple[str, ...]:
    return clue.label or clue.sentence


def known_from(plans: list[Plan]) -> Known:
    phrases = frozenset(example.clue for plan in plans for example in plan.examples)
    return Known(phrases, frozenset(word for clue in phrases for word in near(clue)))


def is_misspelled(word: str, known: Known) -> bool:
    """Two neighbouring letters changed places in a word that training has."""
    swapped = (word[:i] + word[i + 1] + word[i] + word[i + 2 :] for i in range(len(word) - 1))
    return word not in known.words and any(other in known.words for other in swapped)


def wording(clue: Clue, known: Known) -> str:
    if any(is_misspelled(word, known) for word in near(clue)):
        return SPELLING
    if any(word not in known.words for word in near(clue)):
        return NEW_WORDS
    return FAMILIAR if clue in known.phrases else NEW_ORDER


def cause(field: str, state: State, values: list[Value], known: Known) -> str:
    """Why did a reader get this field of a readable page wrong?"""
    if state not in (*HAS_ANSWER, State.ABSENT):
        return UNCLEAR_PAGE
    unread = [v for v in values if v.truth == (field,) and not v.right]
    if unread:
        return wording(clue_for(unread[0].candidate), known)
    intruders = [v for v in values if field in v.said and field not in v.truth]
    if any(v.truth != (NOT_AN_ANSWER,) for v in intruders):
        return TAKEN
    return UNRELATED if intruders else NO_VALUE_BESIDE


def values_of(plan: Plan, decision: Decide) -> list[Value]:
    candidates = find_candidates(plan.segments, centered_labels=False)
    examples = [e for e in plan.examples if e.clue.kind != NO_VALUE]
    return [
        Value(candidate, example.fields, *decision(candidate))
        for candidate, example in zip(candidates, examples, strict=True)
    ]


def decisions() -> dict[str, Decide]:
    model = load_model()

    @cache
    def ask(clue: Clue) -> tuple[list[str], bool]:
        scores = model.scores(clue)
        fields = decide(scores, model.limits)
        return fields, len(fields) == 1 and scores[fields[0]] >= model.limits.clear

    def match(candidate: Candidate) -> tuple[list[str], bool]:
        fields = pattern_reader.fields_for(candidate)
        return list(fields), len(fields) == 1

    return {
        "patterns": match,
        "trained": lambda candidate: ask(clue_for(candidate)),
    }


def by_value(values: list[Value], known: Known) -> dict:
    """What happens to each value that clearly belongs to one field, by its wording."""
    counts: dict[str, Counter] = {}
    for value in values:
        if len(value.truth) > 1 or value.truth == (NOT_AN_ANSWER,):
            continue
        said = "right field" if value.right else (
            "wrong field" if value.sure else "unsure" if value.said else "left out"
        )  # fmt: skip
        counts.setdefault(wording(clue_for(value.candidate), known), Counter())[said] += 1
    return {name: dict(sorted(counts[name].items())) for name in CAUSES if name in counts}


def phrases_missed(values: list[Value], known: Known, count: int = 15) -> list[dict]:
    """The phrases that most often keep a reader from the right field."""
    found: Counter = Counter()
    for value in values:
        if len(value.truth) == 1 and value.truth != (NOT_AN_ANSWER,) and not value.right:
            clue = clue_for(value.candidate)
            new = tuple(w for w in dict.fromkeys(near(clue)) if w not in known.words)
            said = tuple(value.said) or ("left out",)
            if value.said and not value.sure:
                said = ("unsure:", *said)
            found[" ".join(near(clue)), value.truth[0], said, new] += 1
    ranked = sorted(found.items(), key=lambda item: (-item[1], item[0]))[:count]
    return [
        {"words": text, "field": field, "said": list(said), "new_words": list(new), "times": times}
        for (text, field, said, new), times in ranked
    ]


def study(reader: str, plans: list[Plan], known: Known, decision: Decide) -> dict:
    name, read, files = READERS[reader]
    _, results, rows = score(SPLIT, DATA / SPLIT, read, files)
    readable = {plan.document.id: plan for plan in plans}
    values = {key: values_of(plan, decision) for key, plan in readable.items()}
    causes: dict[str, Counter] = {}
    examples: dict[str, Row] = {}
    for row in sorted(rows, key=lambda r: HARM.index(r.result) if r.result in HARM else -1):
        if row.result in GOOD:
            continue
        plan = readable.get(row.document)
        why = SCAN if plan is None else cause(
            row.field, plan.document.fields[row.field].state, values[row.document], known
        )  # fmt: skip
        causes.setdefault(why, Counter())[row.result] += 1
        examples.setdefault(why, row)
    everything = [value for found in values.values() for value in found]
    return {
        "reader": results["reader"],
        "reader_sha256": results["reader_sha256"],
        "answers_sha256": results["answers_sha256"],
        "documents": results["documents"],
        "failed_pdfs": len(results["failed_pdfs"]),
        "all": results["all"],
        "readable": results["without_failed_pdfs"],
        "by_field": {
            field: results["by_field"][field]["same_value"] for field in results["by_field"]
        },
        "mistakes": sum(sum(counts.values()) for counts in causes.values()),
        "causes": {name: dict(sorted(causes[name].items())) for name in CAUSES if name in causes},
        "examples": {
            name: {
                "document": row.document, "field": row.field, "result": row.result,
                "truth": row.truth, "said": f"{row.status}: {row.predicted}"[:200],
            }
            for name in CAUSES if name in examples and (row := examples[name])
        },
        "values": by_value(everything, known),
        "phrases": phrases_missed(everything, known),
    }  # fmt: skip


def report(found: dict[str, dict]) -> str:
    readers = list(found.values())
    first = readers[0]
    titles = [f"“{one['reader']}”" for one in readers]
    results = lambda one, name: one["readable"]["results"].get(name, 0)  # noqa: E731
    fields = first["readable"]["right_result"]["of"]

    def shares(name, key):
        return [name, *(percent(one["readable"][key]) for one in readers)]

    causes = [name for name in CAUSES if any(name in one["causes"] for one in readers)]
    text = [
        f"# The two readers side by side, on {SPLIT}",
        "",
        "Made by `python -m evaluation.compare`. Do not edit it.",
        "[docs/comparison.md](../../docs/comparison.md) explains what it means.",
        "",
        "**This is development data, not a fair test.** The patterns were improved with it.",
        f"Both readers got the same {first['documents']} PDFs and the same answers"
        f" (`{first['answers_sha256'][:12]}`).",
        "",
        f"## Results on the {fields // len(FIELDS)} PDFs with text",
        "",
        *table(
            ["Measure", *titles],
            [
                shares("Right result", "right_result"),
                shares("Same words and value", "exact_match"),
                shares("Same value after changing units", "same_value"),
                shares("Given values that are right", "precision"),
                shares("Missing fields recognised", "missing_field_detection"),
                ["Values missed", *(results(one, MISSED) for one in readers)],
                ["Wrong values", *(results(one, WRONG) for one in readers)],
                ["Values for an absent field", *(results(one, INVENTED) for one in readers)],
                ["Picked one on an unclear page", *(results(one, CHOSE) for one in readers)],
                ["Said ambiguous", *(one["readable"]["said_ambiguous"] for one in readers)],
                shares("Unclear fields flagged", "unclear_fields_flagged"),
                ["PDFs that could not be read", *(o["failed_pdfs"] for o in readers)],
            ],
        ),
        "## Values found, by field",
        "",
        "All PDFs, with the scans.",
        "",
        *table(
            ["Field", *titles],
            [[f"`{f}`", *(percent(one["by_field"][f]) for one in readers)] for f in FIELDS],
        ),
        "## Causes of mistakes",
        "",
        "One mistake is one field of one PDF without a right result. Scans are counted too.",
        "",
        *table(
            ["Cause", *titles],
            [
                [name, *(percent(ratio(sum(one["causes"].get(name, {}).values()), one["mistakes"]))
                         for one in readers)]
                for name in causes
            ],
        ),
    ]  # fmt: skip
    for one in readers:
        text += [
            f"## “{one['reader']}”: what happens to each clear value",
            "",
            *table(
                ["Words beside the value", "Right field", "Wrong field", "Unsure", "Left out"],
                [
                    [name, percent(ratio(counts.get("right field", 0), sum(counts.values()))),
                     *(counts.get(key, 0) for key in ("wrong field", "unsure", "left out"))]
                    for name, counts in one["values"].items()
                ],
            ),
            "The phrases that cost the most:",
            "",
            *table(
                ["Words", "Belongs to", "The reader said", "Not in training", "Times"],
                [[p["words"], f"`{p['field']}`", " ".join(p["said"]),
                  ", ".join(p["new_words"]) or "–", p["times"]] for p in one["phrases"]],
            ),
            "One example of each cause:",
            "",
            *table(
                ["Cause", "PDF", "Field", "Result", "Right answer", "Reader"],
                [[name, e["document"], f"`{e['field']}`", e["result"], e["truth"], e["said"]]
                 for name, e in one["examples"].items()],
            ),
        ]  # fmt: skip
    return "\n".join(text).rstrip() + "\n"


def speed(repeats: int = 3) -> dict:
    """Time for each PDF from bytes to prediction, and the most memory that Python used."""
    paths = sorted((DATA / SPLIT / "pdfs").glob("*.pdf"))
    files = [path.read_bytes() for path in paths]
    start = perf_counter()
    trained_reader.Model.model_validate_json(trained_reader.MODEL_FILE.read_text("utf-8"))
    loading = perf_counter() - start
    found: dict = {
        "computer": f"{platform.system()} {platform.machine()}, Python {platform.python_version()}",
        "pdfs": len(files),
        "load_model_ms": round(1000 * loading, 1),
        "model_file_kb": round(trained_reader.MODEL_FILE.stat().st_size / 1024),
    }
    load_model()
    for name, (_, read, _) in READERS.items():
        times = sorted(min(_time(read, data) for _ in range(repeats)) for data in files)
        tracemalloc.start()
        for data in files[:50]:
            read(data)
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        found[name] = {
            "median_ms": round(1000 * times[len(times) // 2], 1),
            "slowest_ms": round(1000 * times[-1], 1),
            "peak_memory_mb": round(peak / 2**20, 1),
        }
    return found


def _time(read: Callable[[bytes], Prediction], data: bytes) -> float:
    start = perf_counter()
    read(data)
    return perf_counter() - start


def main(arguments: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--speed", action="store_true", help="measure time and memory too")
    options = parser.parse_args(arguments)
    OUT.mkdir(parents=True, exist_ok=True)
    known = known_from(load_plans("train")[0])
    plans, _ = load_plans(SPLIT)
    found = {name: study(name, plans, known, how) for name, how in decisions().items()}
    text = json.dumps(found, indent=1, ensure_ascii=False) + "\n"
    (OUT / "comparison.json").write_text(text, encoding="utf-8")
    (OUT / "comparison.md").write_text(report(found), encoding="utf-8")
    for one in found.values():
        print(f"{one['reader']}: {percent(one['readable']['right_result'])} right")
    if options.speed:
        measured = speed()
        (OUT / "speed.json").write_text(json.dumps(measured, indent=1) + "\n", encoding="utf-8")
        print(json.dumps(measured))
    print(f"Written to {OUT}")


if __name__ == "__main__":
    main()
