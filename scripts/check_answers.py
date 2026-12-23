"""Compare the known answers in the test set with what the checks report.

Run this after changing a limit. It lists each answer that no longer matches, so you
can work it out again and edit answers.yaml. It never changes an answer itself.
"""

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from zonara.checks import check_project, load_rulebook  # noqa: E402
from zonara.models import Project, Status  # noqa: E402

TESTSET = ROOT / "testset"
SETS = ("practice", "locked")


def load(set_name: str, file: str) -> dict:
    return yaml.safe_load((TESTSET / set_name / file).read_text(encoding="utf-8"))


def differences(facts: dict, answer: dict, rulebook: dict) -> list[str]:
    """Explain every way the report differs from the known answer."""
    report = check_project(Project(**facts), rulebook)
    problems, missing = answer.get("problems", {}), answer.get("missing", [])
    found = []
    if report.status != answer["outcome"]:
        found.append(f"overall: answer says {answer['outcome']}, checks say {report.status}")

    for result in report.results:
        if result.rule_id in problems:
            expected = Status.PROBLEM
        elif result.rule_id in missing:
            expected = Status.MISSING
        else:
            expected = Status.PASS
        if result.status != expected:
            found.append(
                f"{result.rule_id}: answer says {expected}, checks say {result.status}. "
                f"{result.message}"
            )
        elif expected == Status.PROBLEM:
            # The status can still match when the limit in the working is out of date.
            working = problems[result.rule_id]
            if not _numbers(working) <= _numbers(result.message):
                found.append(f"{result.rule_id}: working is '{working}'. {result.message}")

    unused = {*problems, *missing} - {r.rule_id for r in report.results}
    found += [f"{rule_id}: in the answer but not in the report" for rule_id in sorted(unused)]
    return found


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"\d[\d,]*(?:\.\d+)?", text.replace(", ", " ")))


def main() -> None:
    rulebook = load_rulebook()
    total = wrong = 0
    for set_name in SETS:
        answers = load(set_name, "answers.yaml")
        for app_id, application in load(set_name, "applications.yaml").items():
            total += 1
            found = differences(application["facts"], answers[app_id], rulebook)
            wrong += bool(found)
            for line in found:
                print(f"{app_id} {line}")
    print(f"{total - wrong} of {total} applications match their known answers.")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
