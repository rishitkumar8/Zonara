"""Check that every rule is documented and has useful worked examples."""

from pathlib import Path

import pytest
import yaml

from zonara.checks import CHECKS, load_rulebook

RULEBOOK = load_rulebook()
EXAMPLES = yaml.safe_load(
    (Path(__file__).parent.parent / "rules" / "examples.yaml").read_text(encoding="utf-8")
)


def test_ten_rules_each_have_a_check():
    ids = [r["id"] for r in RULEBOOK["rules"]]
    assert len(ids) == 10
    assert set(ids) == set(CHECKS)


@pytest.mark.parametrize("rule", RULEBOOK["rules"], ids=lambda r: r["id"])
def test_rule_is_documented(rule):
    assert rule["section"].startswith("23.")
    assert rule["quote"] and rule["limits"] and rule["page"]
    assert RULEBOOK["sources"][rule["source"]]["url"].startswith("https://")


@pytest.mark.parametrize("rule", RULEBOOK["rules"], ids=lambda r: r["id"])
def test_rule_has_examples_of_both_results(rule):
    examples = EXAMPLES[rule["id"]]
    assert len(examples) >= 3
    assert {e["expected"] for e in examples} == {"pass", "problem"}
