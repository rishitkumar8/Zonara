"""Check the generator on a small sample, and check that each data check can fail.

The full 2,220 applications are made and checked by GitHub with python -m dataset.validate.
"""

import json
import re
import shutil
from pathlib import Path

import pytest

from dataset import leaks, make, validate
from dataset.layouts import FAMILIES, TEST_FAMILIES
from dataset.sample import EVERYDAY, choose
from dataset.wording import WORDING
from scripts import make_pdfs
from zonara.models import Project
from zonara.plan_schema import (
    FIELDS,
    CannotConvert,
    Document,
    Kind,
    Reading,
    State,
    convert,
    json_schema,
)

ROOT = Path(__file__).parent.parent
COUNTS = {"train": 300, "validation": 60, "practice": 20}


@pytest.fixture(scope="module")
def splits(tmp_path_factory):
    folder = tmp_path_factory.mktemp("plans")
    for name, count in COUNTS.items():
        make.make(name, count, folder / name)
    return {name: validate.load(name, folder / name) for name in COUNTS}


@pytest.fixture
def practice(splits, tmp_path):
    """A copy that a test can break."""
    shutil.copytree(splits["practice"].folder, tmp_path / "practice")
    return validate.load("practice", tmp_path / "practice")


# The schema


def test_the_fields_are_the_facts_that_the_checks_need():
    assert {*FIELDS, "special_cases"} == set(Project.model_fields)


def test_the_saved_schema_is_current():
    saved = (ROOT / "dataset" / "schema_v1.json").read_text(encoding="utf-8")
    assert saved == json_schema(), "Run: python -m zonara.plan_schema > dataset/schema_v1.json"


@pytest.mark.parametrize(
    "kind, text, unit, value",
    [
        ("area", "1,000 SF", "sq ft", 1000),
        ("area", "980 sq. ft.", "sq ft", 980),
        ("area", "0.115 acres", "acre", 5009.4),
        ("length", "24'-6\"", "ft and in", 24.5),
        ("length", "24 ft 6 in", "ft and in", 24.5),
        ("length", "294 in.", "in", 24.5),
        ("length", "24.5 feet", "ft", 24.5),
        ("pitch", "4 in 12", None, 4),
        ("yes or no", "N", None, False),
        ("count", "0", None, 0),
    ],
)
def test_convert_keeps_the_unit_that_was_written(kind, text, unit, value):
    found = convert(Kind(kind), text)
    assert (found.written_unit, found.value, found.approximate) == (unit, value, False)


def test_convert_ranges_and_approximate_values():
    found = convert(Kind.LENGTH, "22 to 24 ft")
    assert (found.low, found.high, found.value) == (22, 24, None)
    for text in ("about 24 ft", "~24 ft", "24 ft ±", "approx. 24 ft"):
        found = convert(Kind.LENGTH, text)
        assert (found.value, found.approximate) == (24, True)


@pytest.mark.parametrize("text", ["", "24", "24 meters", "24 sq ft", "tall", "24 to 22 ft"])
def test_convert_refuses_what_it_does_not_understand(text):
    with pytest.raises(CannotConvert):
        convert(Kind.LENGTH, text)


def test_a_reading_must_make_sense():
    for wrong in (
        {"state": State.STATED},
        {"state": State.ABSENT, "value": 3},
        {"state": State.RANGE, "low": 1},
        {"state": State.ILLEGIBLE},
    ):
        with pytest.raises(ValueError):
            Reading(**wrong)


# The generator


@pytest.mark.parametrize("name", COUNTS)
def test_every_check_passes_on_a_new_sample(splits, name):
    split = splits[name]
    assert validate.check_ids(split, COUNTS[name]) == []
    assert validate.check_pdfs_match_answers(split) == []
    assert validate.check_values(split) == []
    assert validate.check_variety(split) == []
    assert validate.check_no_personal_data(split) == []


def test_nothing_is_shared_between_splits_or_with_the_final_test(splits):
    assert validate.check_no_leaks(list(splits.values())) == []


def test_the_same_seed_gives_the_same_files(tmp_path):
    for name in ("a", "b"):
        make.make("practice", 12, tmp_path / name)
    files = [file for file in (tmp_path / "a").rglob("*.*")]
    assert len(files) == 13
    for file in files:
        assert file.read_bytes() == (tmp_path / "b" / file.relative_to(tmp_path / "a")).read_bytes()


def test_another_seed_gives_other_files(tmp_path):
    first = make.make("practice", 3, tmp_path / "a")
    second = make.make("practice", 3, tmp_path / "b", seed=1)
    assert [d.fields for d in first] != [d.fields for d in second]


def test_the_manifest_has_2000_training_records():
    recorded = json.loads(make.MANIFEST.read_text(encoding="utf-8"))["splits"]
    assert {name: split["count"] for name, split in recorded.items()} == make.COUNTS
    assert recorded["train"]["count"] == 2000


# Added to the rules after the plan reader was trained. The dataset has no words for them, and the
# reader does not look for them in a PDF, so the user must tick them. Adding words changes the
# dataset and the model.
NOT_IN_THE_DATASET = {"Queen Anne Boulevard lot", "corner lot without a confirmed front"}


def test_all_fields_and_cases_have_words_in_every_split():
    for wording in WORDING.values():
        assert set(wording.labels) == set(wording.sentences) == set(FIELDS)
        assert set(wording.cases) == set(make_pdfs.SPECIAL_CASES) - NOT_IN_THE_DATASET


def test_no_wording_is_shared_between_splits_or_with_the_final_test():
    used = {text.lower() for pair in make_pdfs.FACTS.values() for text in pair}
    used |= {text.lower() for text in make_pdfs.SPECIAL_CASES.values()}
    for wording in WORDING.values():
        ours = {text for texts in wording.labels.values() for text in texts}
        ours |= {text for texts in wording.sentences.values() for text in texts}
        ours |= {text for texts in wording.cases.values() for text in texts}
        ours |= {*wording.no_cases, *wording.distractions, *(label for label, _ in wording.decoys)}
        ours = {text.lower() for text in ours}
        assert not ours & used
        used |= ours


def test_an_ambiguous_label_cannot_be_worked_out(splits):
    """At least two fields must be possible, and neither may be given clearly elsewhere."""
    for document in splits["train"].documents:
        unclear = [n for n, r in document.fields.items() if r.state == State.AMBIGUOUS]
        assert len(unclear) != 1, document.id
        for name in unclear:
            assert sorted(document.fields[name].mentions[0].could_be) == sorted(unclear)


# The split


def test_no_layout_is_in_two_splits():
    groups = [*FAMILIES.values(), TEST_FAMILIES]
    names = [name for group in groups for name in group]
    assert len(names) == len(set(names))


def test_only_the_fingerprint_command_opens_the_locked_applications():
    for path in [p for f in ("dataset", "evaluation", "training", "zonara") for p in (ROOT / f).glob("*.py")]:
        if path.name != "leaks.py":
            assert "locked" not in path.read_text(encoding="utf-8"), path.name
    # The fingerprints are only hashes, so they give no answers away.
    saved = json.loads(leaks.TEST_FINGERPRINTS.read_text(encoding="utf-8"))
    for kind in ("documents", "projects", "lines"):
        assert saved[kind] and all(re.fullmatch(r"[0-9a-f]{16}", item) for item in saved[kind])


# Each check must notice what it is for


def test_a_missing_or_extra_record_is_noticed(practice):
    assert validate.check_ids(practice, 21)
    practice.documents[3].id = "PR-0001"
    assert validate.check_ids(practice, 20)


def test_swapped_pdfs_are_noticed(practice):
    pdfs = practice.folder / "pdfs"
    one, two = pdfs / "PR-0001.pdf", pdfs / "PR-0002.pdf"
    first, second = one.read_bytes(), two.read_bytes()
    one.write_bytes(second)
    two.write_bytes(first)
    problems = validate.check_pdfs_match_answers(practice)
    assert any("belongs to another record" in problem for problem in problems)


def test_a_wrong_answer_is_noticed(practice):
    readings = [r for d in practice.documents for r in d.fields.values() if r.state == State.STATED]
    mention = next(r for r in readings if r.mentions[0].written_unit == "ft").mentions[0]
    mention.value = mention.value + 1
    assert any("converted differently" in p for p in validate.check_values(practice))
    mention.value = 5000.0
    mention.text = "5000 ft"
    assert any("not plausible" in p for p in validate.check_values(practice))
    assert any("not in its box" in p for p in validate.check_pdfs_match_answers(practice))


@pytest.mark.parametrize(
    "text", ["12 Pine Street", "(206) 555-0200", "123456-7890", "someone@example.com"]
)
def test_real_looking_details_are_noticed(practice, text):
    practice.texts["PR-0001"][0] += f" {text} "
    assert validate.check_no_personal_data(practice)


def test_shared_documents_and_wording_are_noticed(splits, practice):
    train = splits["train"]
    copied = next(d for d in train.documents if d.text_layer and len(d.project_facts()) > 12)
    practice.documents.append(copied)
    practice.texts[copied.id] = train.texts[copied.id]
    problems = " ".join(validate.check_no_leaks([train, practice]))
    for kind in ("document", "project", "layout", "line"):
        assert f"{kind} " in problems


def test_a_copy_of_a_test_application_is_noticed(practice):
    texts = leaks.page_texts(ROOT / "testset" / "practice" / "pdfs" / "P01.pdf")
    practice.texts["PR-0001"] = texts
    practice.documents[0].text_layer = True
    problems = " ".join(validate.check_no_leaks([practice]))
    assert "is in test and practice" in problems


# The ten for a person to check


def test_the_ten_are_not_only_easy(splits):
    documents = splits["train"].documents
    for seed in range(20):
        chosen = choose(documents, seed)
        assert len({d.id for d in chosen}) == 10
        assert sum(bool(set(d.conditions) - EVERYDAY) for d in chosen) >= 5


def test_documents_can_be_saved_and_loaded(splits):
    for document in splits["practice"].documents:
        assert Document.model_validate_json(document.model_dump_json()) == document
