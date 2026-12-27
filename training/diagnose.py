"""Look for shortcuts: what did the model really learn, and what happens with new words?

    python -m training.diagnose

It uses the training and validation parts only, and writes evaluation/trained/diagnosis.{json,md}.
None of the models that it trains here are kept.
"""

import json
import sys
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from difflib import SequenceMatcher
from functools import cache

from dataset.wording import TRAIN
from evaluation.score import CORRECT, GAVE_A_VALUE, ROOT, Row, percent, ratio, table
from zonara.plan_schema import FIELDS
from zonara.prediction import Status
from zonara.trained_reader import (
    MODEL_FILE,
    NO_VALUE,
    NOT_AN_ANSWER,
    Clue,
    Model,
    decide,
    load_model,
    read_with_model,
    words,
)

from . import city_wording
from .examples import Example, Plan, load_plans
from .fit import Recipe, fit
from .train import answers_of, build, grade

OUT = ROOT / "evaluation" / "trained"
FOLDS = 4
BANDS = ((0.5, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 0.9), (0.9, 1.01))


def recipe_of(model: Model) -> Recipe:
    kept = {key: model.training[key] for key in ("strength", "drop", "copies", "seed")}
    return Recipe(model.settings, **kept)


def only_the_kind(example: Example) -> Example:
    return replace(example, clue=Clue(example.clue.kind, (), (), (), (), ()))


def variants(recipe: Recipe) -> dict[str, tuple[Recipe, Callable[[Example], Example]]]:
    """The same training with one thing taken away."""

    def without(**change) -> Recipe:
        return replace(recipe, settings=recipe.settings.model_copy(update=change))

    def same(example: Example) -> Example:
        return example

    return {
        "The saved model": (recipe, same),
        "No parts of words": (without(letters=False), same),
        "No pairs of words": (without(pairs=False), same),
        "No words from the rest of the sentence": (without(sentence=False), same),
        "No column titles": (without(column=False), same),
        "No hiding of words while learning": (replace(recipe, drop=0.0), same),
        "No words at all, only the kind of value": (replace(recipe, drop=0.0), only_the_kind),
    }


def _ablate(job: tuple[str, list[Example], list[Plan]]) -> dict:
    name, examples, validation = job
    model = load_model()
    recipe, change = variants(recipe_of(model))[name]
    trained = build(fit([change(e) for e in examples], recipe), recipe, model.limits)
    return {"variant": name, **grade(answers_of(trained, validation))}


@cache
def wording_of(clue: Clue) -> dict[str, int]:
    """Which label or sentence of the generator is this? The answer is its number, by field.
    Spelling mistakes are allowed."""
    text = " ".join(clue.label or clue.sentence)
    found = {}
    for name in FIELDS:
        for group in (TRAIN.labels[name], TRAIN.sentences[name]):
            for number, phrase in enumerate(group):
                known = " ".join(words(phrase.replace("{}", " ")))
                if SequenceMatcher(None, known, text, autojunk=False).ratio() > 0.93:
                    found[name] = number
    return found


def _hold_out(job: tuple[int, list[Example]]) -> dict[str, Counter]:
    """Hide some wordings of every field from training, and then ask about exactly those."""
    fold, examples = job
    model = load_model()
    recipe = recipe_of(model)
    held: list[Example] = []
    rest: list[Example] = []
    for example in examples:
        numbers = wording_of(example.clue).values()
        (held if any(number % FOLDS == fold for number in numbers) else rest).append(example)
    trained = build(fit(rest, recipe), recipe, model.limits)
    results: dict[str, Counter] = {name: Counter() for name in FIELDS}
    for example in held:
        if example.document in city_wording.SOURCES:
            continue  # it is hidden too, but the question is about our own pages
        if example.clue.kind == NO_VALUE or len(example.fields) > 1:
            continue
        name = example.fields[0]
        if name == NOT_AN_ANSWER:
            continue  # such as the limit in the table row of a held-out label
        said = decide(trained.scores(example.clue), model.limits)
        single = len(said) == 1
        right = "right" if said == [name] else "wrong field" if single else "unsure"
        results[name][right if said else "not an answer"] += 1
    return results


def by_score(model: Model, plans: list[Plan], rows: list[Row]) -> list[dict]:
    """Are values with a higher score right more often?"""
    scores = {}
    for plan in plans:
        for name, found in read_with_model(plan.segments, model).fields.items():
            if found.status == Status.FOUND:
                scores[plan.document.id, name] = found.score or 0
    bands = []
    for low, high in BANDS:
        inside = [r for r in rows if low <= scores.get((r.document, r.field), -1) < high]
        given = [r for r in inside if r.result in GAVE_A_VALUE]
        right = sum(r.result == CORRECT for r in given)
        bands.append({"from": low, "to": min(high, 1), "right": ratio(right, len(given))})
    return bands


def strongest_words(model: Model, count: int = 6) -> dict[str, list[str]]:
    found = {}
    for index, name in enumerate(model.classes):
        whole = [f for f in model.weights if f.startswith(("word ", "pair "))]
        best = sorted(whole, key=lambda f: -model.weights[f][index])[:count]
        found[name] = [f.split(" ", 1)[1] for f in best]
    return found


def report(d: dict) -> str:
    def result(row):
        share = percent(ratio(row["right"], row["of"]))
        return [share, row["false_values"]]

    held = d["new_wording"]
    totals: Counter[str] = Counter()
    for counts in held.values():
        totals.update(counts)
    kinds = ("right", "wrong field", "unsure", "not an answer")

    def line(name, counts):
        total = sum(counts.values())
        return [name, percent(ratio(counts.get("right", 0), total))] + [
            counts.get(kind, 0) for kind in kinds[1:]
        ]

    examples = d["examples_by_field"]
    text = [
        "# What the trained reader learned",
        "",
        "Made by `python -m training.diagnose`. Do not edit it.",
        "[docs/model-card.md](../../docs/model-card.md) explains what this means.",
        "",
        "## Familiar and unfamiliar words",
        "",
        *table(
            ["Applications", "Right result", "False values"],
            [
                ["Training, which it learned from", *result(d["training"])],
                ["Validation, with other words and layouts", *result(d["ablation"][0])],
            ],
        ),
        "## Training again without some of the words",
        "",
        f"Each field has a few wordings in the training part. Here the model learns {FOLDS} times,",
        "each time without some wordings, and then has to place exactly those values.",
        "",
        *table(
            ["Field", "Right", "Wrong field", "Unsure", "Said not an answer"],
            [line("**All**", totals), *[line(f"`{n}`", counts) for n, counts in held.items()]],
        ),
        "## Training again with one thing taken away",
        "",
        "Scored on validation.",
        "",
        *table(
            ["Model", "Right result", "False values"],
            [[row["variant"], *result(row)] for row in d["ablation"]],
        ),
        "## Does a higher score mean more?",
        "",
        "Values that the model gave on validation, by its own score.",
        "",
        *table(
            ["Score", "Values that are right"],
            [[f"{b['from']} to {b['to']}", percent(b["right"])] for b in d["by_score"]],
        ),
        "## Examples and strongest words",
        "",
        *table(
            ["Field", "Training examples", "Words that point to it most"],
            [[f"`{n}`" if n in FIELDS else n, examples[n], ", ".join(w)]
             for n, w in d["strongest_words"].items()],
        ),
    ]  # fmt: skip
    return "\n".join(text).rstrip() + "\n"


def main() -> int:
    if not MODEL_FILE.exists():
        sys.exit("Train the model first: python -m training.train")
    model = load_model()
    plans, _ = load_plans("train")
    validation, _ = load_plans("validation")
    examples = [example for plan in plans for example in plan.examples]
    examples += city_wording.examples(examples)
    quarter = [plans[i::4] for i in range(4)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = [(name, examples, validation) for name in variants(recipe_of(model))]
        ablation = pool.map(_ablate, jobs)
        folds = pool.map(_hold_out, [(fold, examples) for fold in range(FOLDS)])
        training = [r for rows in pool.map(answers_of, [model] * 4, quarter) for r in rows]
        held: dict[str, Counter] = {name: Counter() for name in FIELDS}
        for fold in folds:
            for name, counts in fold.items():
                held[name].update(counts)
        content = {
            "training": grade(training),
            "ablation": list(ablation),
            "new_wording": {name: dict(sorted(counts.items())) for name, counts in held.items()},
            "by_score": by_score(model, validation, answers_of(model, validation)),
            "strongest_words": strongest_words(model),
            "examples_by_field": model.training["examples_by_field"],
        }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "diagnosis.json").write_text(json.dumps(content, indent=1) + "\n", encoding="utf-8")
    (OUT / "diagnosis.md").write_text(report(content), encoding="utf-8")
    print(f"Written to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
