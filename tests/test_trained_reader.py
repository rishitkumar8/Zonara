"""Check the saved model, what it can see, and that training never opens the wrong applications."""

import json
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
import yaml
from pydantic import ValidationError

from dataset import make
from dataset.wording import VALIDATION
from training import city_wording, examples, train
from training.examples import BrokenLabel, Example, load_plans, make_examples
from training.fit import Recipe, fit
from zonara.candidates import find_candidates
from zonara.pdf_text import read_text
from zonara.plan_schema import FIELDS, Kind, State
from zonara.prediction import Prediction, Status
from zonara.trained_reader import (
    ALLOWED,
    CLASSES,
    MODEL_FILE,
    NOT_AN_ANSWER,
    Clue,
    Limits,
    Model,
    Settings,
    clue_for,
    decide,
    features,
    load_model,
    read_pdf,
    words,
)

ROOT = Path(__file__).parent.parent


def clue(label="", kind=Kind.LENGTH, **more) -> Clue:
    parts = {name: words(more.get(name, "")) for name in ("before", "after", "column", "sentence")}
    return Clue(kind.value, words(label), **parts)


def tiny(*pairs) -> list[Example]:
    return [Example(clue(label), fields, "X") for label, fields in pairs]


LESSONS = tiny(
    ("Rear yard", ("rear_setback_ft",)),
    ("Front yard", ("front_setback_ft",)),
    ("Setback", ("rear_setback_ft", "front_setback_ft")),
    ("Fence height", (NOT_AN_ANSWER,)),
)
RECIPE = Recipe(Settings(), strength=1e-4, drop=0.0)
LIMITS = Limits(clear=0.5, possible=0.2)


@pytest.fixture(scope="module")
def plans_folder(tmp_path_factory):
    """Small new training and validation parts, so the tests do not need data/plans."""
    folder = tmp_path_factory.mktemp("plans")
    for split, count in (("train", 20), ("validation", 6)):
        make.make(split, count, folder / split, seed=5)
    return folder


# The data


@pytest.mark.parametrize("part", ["practice", "locked", "test", ".", "../testset/practice"])
def test_training_refuses_every_other_part(part, plans_folder):
    with pytest.raises(PermissionError):
        load_plans(part, plans_folder)


def test_records_of_another_part_stop_training(plans_folder, tmp_path):
    (tmp_path / "train").symlink_to(plans_folder / "validation")
    with pytest.raises(BrokenLabel, match="another part"):
        load_plans("train", tmp_path)


def test_a_changed_pdf_stops_training(tmp_path):
    make.make("train", 2, tmp_path / "train", seed=5)
    with (tmp_path / "train" / "pdfs" / "TR-0001.pdf").open("ab") as file:
        file.write(b" ")
    with pytest.raises(SystemExit, match="has changed"):
        load_plans("train", tmp_path)


def test_a_wrong_label_stops_training(plans_folder):
    plans, _ = load_plans("train", plans_folder)
    document = plans[0].document.model_copy(deep=True)
    mention = next(r.mentions[0] for r in document.fields.values() if r.state == State.STATED)
    mention.page = 99
    with pytest.raises(BrokenLabel, match="matches 0 values"):
        list(make_examples(document, plans[0].segments))


def test_every_known_value_becomes_one_example(plans_folder):
    plans, left_out = load_plans("train", plans_folder)
    assert len(plans) + sum(left_out.values()) == 20
    for plan in plans:
        mentions = {
            id(m) if not m.could_be else (m.text, tuple(m.boxes))
            for reading in plan.document.fields.values()
            for m in reading.mentions
            if m.text is not None
        }
        answers = [e for e in plan.examples if e.fields != (NOT_AN_ANSWER,)]
        assert len([e for e in answers if e.clue.kind != "no value"]) == len(mentions)


# What the model can see


def test_the_model_never_sees_numbers_places_or_the_file_name(plans_folder):
    plan = load_plans("train", plans_folder)[0][0]
    for candidate in find_candidates(plan.segments):
        moved = replace(candidate, text="1", page=9, box=(0, 0, 1, 1))
        assert clue_for(moved) == clue_for(candidate)
        for name in features(clue_for(candidate), Settings()):
            assert not any(letter.isdigit() for letter in name)
            assert plan.document.id.lower() not in name


def test_the_unit_and_the_size_of_a_number_change_nothing():
    assert words("The lot is 5,000 sq ft today") == words("The lot is 9 acres today")


def test_filler_words_are_left_out():
    assert words("This was submitted on") == ("submitted",)


# Learning


def test_it_learns_the_words_and_shares_a_vague_label():
    model = train.build(fit(LESSONS, RECIPE), RECIPE, LIMITS)
    assert decide(model.scores(clue("Rear yard")), LIMITS) == ["rear_setback_ft"]
    assert decide(model.scores(clue("Fence height")), LIMITS) == []
    vague = model.scores(clue("Setback"))
    assert vague["rear_setback_ft"] == pytest.approx(vague["front_setback_ft"], abs=0.05)


def test_the_same_seed_gives_the_same_model():
    recipe = replace(RECIPE, drop=0.4)
    assert fit(LESSONS, recipe) == fit(LESSONS[::-1], recipe)
    assert fit(LESSONS, recipe) != fit(LESSONS, replace(recipe, seed=1))


def test_a_value_can_only_be_a_field_of_its_own_kind():
    model = load_model()
    for kind in Kind:
        for name in model.scores(clue("Rear yard, lot size and date", kind)):
            assert name == NOT_AN_ANSWER or FIELDS[name].kind == kind


# The city's own words


def test_every_city_phrase_has_a_source_and_fields_of_one_kind():
    for phrase in city_wording.PHRASES:
        assert phrase.source in city_wording.SOURCES
        assert len({FIELDS[name].kind for name in phrase.fields}) == 1
        assert words(phrase.text) and not any(letter.isdigit() for letter in phrase.text)
    assert {name for phrase in city_wording.PHRASES for name in phrase.fields} == set(FIELDS)
    assert all(".seattle.gov/" in url or "//seattle.gov/" in url
               for url in city_wording.SOURCES.values())  # fmt: skip


def test_no_city_phrase_is_a_phrase_from_the_validation_pages():
    """Otherwise a better validation score would only show that the model saw the answers."""
    pages = VALIDATION
    known = {
        words(text.replace("{}", " "))
        for group in (pages.labels, pages.sentences)
        for texts in group.values()
        for text in texts
    }
    assert not known & {words(phrase.text) for phrase in city_wording.PHRASES}


@pytest.mark.parametrize("phrase", city_wording.PHRASES, ids=lambda phrase: phrase.text)
def test_the_saved_model_knows_the_words_of_the_city(phrase):
    """Trained model 1 left out "sleeping rooms", and called principal homes unclear."""
    model = load_model()
    found = decide(model.scores(clue(phrase.text, FIELDS[phrase.fields[0]].kind)), model.limits)
    assert set(found) == set(phrase.fields)


@pytest.mark.parametrize(
    ("before", "kind", "field"),
    [
        ("Sleeping rooms in the backyard home:", Kind.COUNT, "bedrooms"),
        ("Counting this one, accessory dwellings will number", Kind.COUNT, "adus"),
    ],
)
def test_two_phrases_that_the_first_model_got_wrong(before, kind, field):
    """The commonest mistake on day 4 was a word that the training pages never had."""
    model = load_model()
    found = decide(model.scores(clue(before=before, sentence=before, kind=kind)), model.limits)
    assert found == [field]


def test_real_plans_stay_out_of_git_and_out_of_the_code():
    """docs/real-plans.md keeps them in private/, which nothing may read or train on."""
    ignored = subprocess.run(["git", "check-ignore", "-q", "private/real-plans/x.pdf"], cwd=ROOT)
    assert ignored.returncode == 0
    for folder in ("training", "dataset", "evaluation", "zonara"):
        for path in (ROOT / folder).glob("*.py"):
            assert "real-plans" not in path.read_text(encoding="utf-8"), path


def test_the_record_for_a_real_plan_has_every_field_and_no_answers():
    text = (ROOT / "docs" / "real-plan-record.yaml").read_text(encoding="utf-8")
    record = yaml.safe_load(text)
    assert set(record["fields"]) == set(FIELDS)
    assert all(value is None for field in record["fields"].values() for value in field.values())


# Deciding


@pytest.mark.parametrize(
    ("shares", "fields"),
    [
        ({"rear_setback_ft": 0.9, NOT_AN_ANSWER: 0.1}, ["rear_setback_ft"]),
        ({"rear_setback_ft": 0.4, "height_ft": 0.4, NOT_AN_ANSWER: 0.2},
         ["rear_setback_ft", "height_ft"]),
        ({"rear_setback_ft": 0.3, "height_ft": 0.1, NOT_AN_ANSWER: 0.6}, []),
    ],
)  # fmt: skip
def test_a_doubtful_value_is_not_given_as_certain(shares, fields):
    assert decide(shares, LIMITS) == fields


# The saved model


def test_the_saved_model_only_learned_from_the_training_part():
    training = load_model().training
    manifest = json.loads((ROOT / "dataset" / "manifest.json").read_text(encoding="utf-8"))
    assert training["data"] == "train"
    assert training["answers_sha256"] == manifest["splits"]["train"]["answers_sha256"]


def test_the_saved_model_gives_every_part_of_the_contract(plans_folder):
    model = load_model()
    plans, _ = load_plans("validation", plans_folder)
    found = 0
    for plan in plans:
        data = (plans_folder / "validation" / "pdfs" / f"{plan.document.id}.pdf").read_bytes()
        prediction = read_pdf(data)
        again = Prediction.model_validate_json(prediction.model_dump_json())
        assert again == prediction and prediction.reader == model.name
        page_text = {}
        for segment in read_text(data)[0]:
            page_text[segment.page] = page_text.get(segment.page, "") + " " + segment.text
        for field in prediction.fields.values():
            if field.status == Status.FOUND:
                found += 1
                assert field.score is not None and field.score >= model.limits.clear
            for mention in field.reading.mentions if field.reading else []:
                assert mention.text in page_text[mention.page]  # nothing is invented
    assert found


def test_a_file_that_is_not_a_pdf_gives_no_values():
    prediction = read_pdf(b"not a pdf")
    assert prediction.failed
    assert all(field.status == Status.UNSUPPORTED for field in prediction.fields.values())


def test_saving_and_loading_changes_nothing(tmp_path):
    model = train.build(fit(LESSONS, RECIPE), RECIPE, LIMITS, {"data": "test"})
    train.save(model, tmp_path / "model.json")
    assert load_model(tmp_path / "model.json") == model


@pytest.mark.parametrize(
    "change",
    [
        {"classes": list(CLASSES[:-1])},
        {"start": [0.0]},
        {"weights": {"word rear": [1.0]}},
        {"weights": {"word rear": [float("nan")] * len(CLASSES)}},
        {"format": 2},
        {"extra": 1},
    ],
)
def test_a_damaged_model_is_refused(change):
    content = json.loads(MODEL_FILE.read_text(encoding="utf-8"))
    with pytest.raises(ValidationError):
        Model.model_validate(content | change)


def test_reading_a_plan_does_not_need_the_training_code():
    code = (
        "import sys, zonara.trained_reader as r; r.load_model();"
        "bad = {'numpy', 'training', 'dataset', 'evaluation'} & set(sys.modules);"
        "sys.exit(str(bad) if bad else 0)"
    )
    subprocess.run([sys.executable, "-c", code], cwd=ROOT, check=True)


def test_python_and_numpy_give_the_same_scores():
    """Training computes with NumPy, and reading with plain Python."""
    model = load_model()
    one = clue("Rear yard")
    rows = np.array([model.weights[f] for f in features(one, model.settings) if f in model.weights])
    sums = (rows.sum(axis=0) + np.array(model.start))[list(ALLOWED[one.kind])]
    shares = np.exp(sums) / np.exp(sums).sum()
    assert list(model.scores(one).values()) == pytest.approx(list(shares))


def test_training_code_names_only_its_own_parts():
    assert examples.get_args(examples.Part) == ("train", "validation")
