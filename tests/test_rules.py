"""Check that every rule is documented and that its worked examples add up."""

from pathlib import Path

import pytest
import yaml

RULES_DIR = Path(__file__).parent.parent / "rules"
RULEBOOK = yaml.safe_load((RULES_DIR / "seattle_2026.yaml").read_text(encoding="utf-8"))
EXAMPLES = yaml.safe_load((RULES_DIR / "examples.yaml").read_text(encoding="utf-8"))
ALL_EXAMPLES = [
    pytest.param(e, id=f"{rule}: {e['facts']}") for rule, group in EXAMPLES.items() for e in group
]


def test_there_are_ten_different_rules():
    assert len({r["id"] for r in RULEBOOK["rules"]}) == len(RULEBOOK["rules"]) == 10


@pytest.mark.parametrize("rule", RULEBOOK["rules"], ids=lambda r: r["id"])
def test_rule_is_documented(rule):
    assert rule["section"].startswith("23.")
    assert rule["quote"] and rule["limits"]
    assert RULEBOOK["sources"][rule["source"]]["url"].startswith("https://")


@pytest.mark.parametrize("rule", RULEBOOK["rules"], ids=lambda r: r["id"])
def test_rule_has_examples_of_both_results(rule):
    examples = EXAMPLES[rule["id"]]
    assert len(examples) >= 3
    assert {e["expected"] for e in examples} == {"pass", "problem"}


@pytest.mark.parametrize("example", ALL_EXAMPLES)
def test_example_adds_up(example):
    value, limit = example["value"], example["limit"]
    ok = value <= limit if example["at_most"] else value >= limit
    assert example["expected"] == ("pass" if ok else "problem")
