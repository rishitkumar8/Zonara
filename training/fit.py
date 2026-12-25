"""The learning itself: find the weight of each word that explains the training examples best.

This is multinomial logistic regression, written in NumPy so that every step can be read. Its error
has one lowest point, so the same data and settings always lead to the same weights.
"""

import random
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from itertools import repeat

import numpy as np

from zonara.trained_reader import ALLOWED, CLASSES, Clue, Settings, features

from .examples import Example

STEPS = 300
DIGITS = 4  # weights are rounded, so that they do not depend on the computer


@dataclass(frozen=True)
class Recipe:
    """The choices that a person or the validation part makes, and not the learning."""

    settings: Settings
    strength: float  # pulls weights towards 0, so that no single word decides too much
    drop: float  # hides this share of words while learning, so that it uses more than one
    copies: int = 6  # with different words hidden
    seed: int = 2027


@dataclass(frozen=True)
class Weights:
    start: list[float]
    rows: dict[str, list[float]]


def fit(examples: list[Example], recipe: Recipe) -> Weights:
    clues, targets, amount = _group(examples, recipe)
    lists = [features(clue, recipe.settings) for clue in clues]  # never empty: the kind is one
    names = sorted({name for found in lists for name in found})
    number = {name: index for index, name in enumerate(names)}
    # Every feature of every example, first in the order of the examples and then of the features.
    which = np.array([number[name] for found in lists for name in found])
    first_of_example = np.cumsum([0, *map(len, lists[:-1])])
    order = np.argsort(which, kind="stable")
    example_of = np.repeat(np.arange(len(lists)), [len(found) for found in lists])[order]
    first_of_feature = np.searchsorted(which[order], np.arange(len(names)))
    allowed = np.full((len(clues), len(CLASSES)), -np.inf, dtype=np.float32)
    for row, clue in enumerate(clues):
        allowed[row, list(ALLOWED[clue.kind])] = 0
    amount = amount / amount.sum()

    # Adam, which takes steps against the slope of the error.
    weights = np.zeros((len(names) + 1, len(CLASSES)), dtype=np.float32)  # the last row is "start"
    speed, spread = np.zeros_like(weights), np.zeros_like(weights)
    slope = np.empty_like(weights)
    for step in range(1, STEPS + 1):
        sums = np.add.reduceat(weights[which], first_of_example) + weights[-1] + allowed
        shares = np.exp(sums - sums.max(axis=1, keepdims=True))
        shares /= shares.sum(axis=1, keepdims=True)
        error = (shares - targets) * amount[:, None]
        slope[:-1] = np.add.reduceat(error[example_of], first_of_feature)
        slope[:-1] += recipe.strength * weights[:-1]
        slope[-1] = error.sum(axis=0)
        speed = 0.9 * speed + 0.1 * slope
        spread = 0.99 * spread + 0.01 * slope**2
        rate = 0.1 * (1 - (step - 1) / STEPS)
        weights -= rate * (speed / (1 - 0.9**step)) / (np.sqrt(spread / (1 - 0.99**step)) + 1e-8)
    if not np.isfinite(weights).all():
        raise FloatingPointError("Training did not settle. Use a larger strength.")
    rounded = [[round(float(value), DIGITS) for value in row] for row in weights]
    rows = {name: row for name, row in zip(names, rounded, strict=False) if any(row)}
    return Weights(start=rounded[-1], rows=rows)


def _group(examples: list[Example], recipe: Recipe) -> tuple[list[Clue], np.ndarray, np.ndarray]:
    """Join examples with the same words. A phrase that is used 100 times counts 10 times as much
    as one that is used once, and not 100 times."""
    totals: dict[Clue, Counter] = defaultdict(Counter)
    for example in examples:
        for name in example.fields:  # a vague label is shared between its possible fields
            totals[example.clue][name] += 1 / len(example.fields)
    rng = random.Random(recipe.seed)
    clues, targets, amounts = [], [], []
    for clue, fields in sorted(totals.items(), key=lambda item: repr(item[0])):
        total = sum(fields.values())
        target = [fields[name] / total for name in CLASSES]
        copies = [clue]
        if recipe.drop:
            copies += [_hide(clue, recipe.drop, rng) for _ in repeat(None, recipe.copies - 1)]
        for copy in copies:
            clues.append(copy)
            targets.append(target)
            amounts.append(total**0.5 / len(copies))
    return clues, np.array(targets, np.float32), np.array(amounts, np.float32)


def _hide(clue: Clue, share: float, rng: random.Random) -> Clue:
    def keep(part):
        return tuple(word for word in part if rng.random() >= share)

    return replace(
        clue,
        label=keep(clue.label),
        before=keep(clue.before),
        after=keep(clue.after),
        sentence=keep(clue.sentence),
    )
