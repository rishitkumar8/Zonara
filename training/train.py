"""Train the plan reader and save it as zonara/plan_model.json.

    python -m training.train            # choose the settings on validation, then save the model
    python -m training.train --keep     # train with the saved settings, and save the model
    python -m training.train --check    # train with the saved settings, and compare

It learns only from the training part and the city's own words in training/city_wording.py. The
validation part only chooses between settings.
"""

import argparse
import json
import platform
import sys
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np

from evaluation.score import CHOSE, DATA, GOOD, INVENTED, ROOT, WRONG, Row, compare, sha256
from zonara.plan_schema import FIELDS
from zonara.prediction import Prediction
from zonara.trained_reader import (
    CLASSES,
    MODEL_FILE,
    Limits,
    Model,
    Settings,
    load_model,
    read_with_model,
)

from . import city_wording
from .examples import Example, Plan, load_plans
from .fit import Recipe, Weights, fit

NAME = "trained model 2"  # 1 did not have the city's words
LOG = ROOT / "evaluation" / "trained" / "choices.json"

STRENGTHS = (3e-4, 1e-4, 3e-5)
DROPS = (0.2, 0.4, 0.6, 0.8)
LIMITS = [Limits(clear=c, possible=p) for c, p in product((0.5, 0.6, 0.7, 0.8), (0.1, 0.2))]

FALSE_VALUES = (WRONG, INVENTED, CHOSE)
SAME = 0.01  # weights may differ this much between computers


def build(weights: Weights, recipe: Recipe, limits: Limits, training: dict | None = None) -> Model:
    return Model(
        format=1,
        name=NAME,
        classes=list(CLASSES),
        settings=recipe.settings,
        limits=limits,
        start=weights.start,
        weights=weights.rows,
        training=training or {},
    )


def answers_of(model: Model, plans: Iterable[Plan]) -> list[Row]:
    rows = []
    for plan in plans:
        output = read_with_model(plan.segments, model)
        prediction = Prediction(reader=model.name, pages=plan.document.pages, **dict(output))
        rows += compare(plan.document, prediction)
    return rows


def grade(rows: list[Row]) -> dict:
    """The number to choose by: right results, minus values that are false but look certain."""
    right = sum(row.result in GOOD for row in rows)
    false = sum(row.result in FALSE_VALUES for row in rows)
    return {"right": right, "false_values": false, "of": len(rows), "grade": right - false}


def _try(job: tuple[Recipe, list[Example], list[Plan]]) -> list[dict]:
    recipe, examples, validation = job
    weights = fit(examples, recipe)
    return [
        {
            "strength": recipe.strength,
            "drop": recipe.drop,
            "limits": limits.model_dump(),
            **grade(answers_of(build(weights, recipe, limits), validation)),
        }
        for limits in LIMITS
    ]


def choose(examples: list[Example], validation: list[Plan]) -> tuple[Recipe, Limits, list[dict]]:
    recipes = [Recipe(Settings(), strength, drop) for strength, drop in product(STRENGTHS, DROPS)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        tried = list(pool.map(_try, [(recipe, examples, validation) for recipe in recipes]))
    trials = [trial for group in tried for trial in group]
    best = max(trials, key=lambda trial: trial["grade"])  # the first one, if there is a tie
    recipe = Recipe(Settings(), best["strength"], best["drop"])
    return recipe, Limits(**best["limits"]), trials


def describe(recipe: Recipe, plans: list[Plan], left_out: dict) -> dict:
    counts = {name: 0 for name in CLASSES}
    for example in (example for plan in plans for example in plan.examples):
        for name in example.fields:
            counts[name] += 1
    return {
        "data": "train",
        "answers_sha256": sha256((DATA / "train" / "answers.jsonl").read_bytes()),
        "applications": len(plans),
        "left_out": dict(left_out),
        "examples": sum(len(plan.examples) for plan in plans),
        "different_examples": len({(e.clue, e.fields) for plan in plans for e in plan.examples}),
        "examples_by_field": counts,
        "city_phrases": len(city_wording.PHRASES),
        "city_phrases_sha256": sha256(repr(city_wording.PHRASES).encode()),
        "strength": recipe.strength,
        "drop": recipe.drop,
        "copies": recipe.copies,
        "seed": recipe.seed,
        "python": platform.python_version(),
        "numpy": np.__version__,
    }


def save(model: Model, path: Path = MODEL_FILE) -> None:
    content = model.model_dump(mode="json")
    weights = content.pop("weights")
    lines = [f"  {json.dumps(name)}: {json.dumps(row)}" for name, row in weights.items()]
    head = json.dumps(content, indent=1)[:-2]
    path.write_text(
        f'{head},\n "weights": {{\n' + ",\n".join(lines) + "\n }\n}\n", encoding="utf-8"
    )


def largest_difference(one: Model, other: Model) -> float:
    zero = [0.0] * len(CLASSES)
    pairs = [(one.start, other.start)]
    for name in one.weights.keys() | other.weights.keys():
        pairs.append((one.weights.get(name, zero), other.weights.get(name, zero)))
    return max(abs(a - b) for rows in pairs for a, b in zip(*rows, strict=True))


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare with the saved model")
    parser.add_argument("--keep", action="store_true", help="do not choose the settings again")
    options = parser.parse_args(arguments)

    plans, left_out = load_plans("train")
    examples = [example for plan in plans for example in plan.examples]
    print(
        f"{len(plans)} training applications, {len(examples)} examples, left out: {dict(left_out)}"
    )

    examples += city_wording.examples(examples)
    print(f"{len(city_wording.PHRASES)} phrases from city documents")

    if options.check or options.keep:
        saved = load_model()
        chosen = {key: saved.training[key] for key in ("strength", "drop", "copies", "seed")}
        recipe = Recipe(saved.settings, **chosen)
    if options.check:
        again = build(fit(examples, recipe), recipe, saved.limits)
        difference = largest_difference(saved, again)
        now = describe(recipe, plans, left_out)
        same_data = all(
            saved.training.get(key) == now[key] for key in ("answers_sha256", "city_phrases_sha256")
        )
        print(f"Largest difference between two weights: {difference:.4f}")
        print("The same model." if same_data and difference <= SAME else "This is another model.")
        return 0 if same_data and difference <= SAME else 1

    if options.keep:
        save(build(fit(examples, recipe), recipe, saved.limits, describe(recipe, plans, left_out)))
        print(f"Saved in {MODEL_FILE.name} with the same settings")
        return 0

    validation, _ = load_plans("validation")
    recipe, limits, trials = choose(examples, validation)
    model = build(fit(examples, recipe), recipe, limits, describe(recipe, plans, left_out))
    save(model)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_text(
        json.dumps({"chosen_on": "validation", "applications": len(validation), "trials": trials},
                   indent=1) + "\n", encoding="utf-8",
    )  # fmt: skip
    print(f"Chosen: strength {recipe.strength}, drop {recipe.drop}, {limits}")
    print(f"Saved {len(model.weights)} features for {len(FIELDS)} fields in {MODEL_FILE.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
