"""Check the scoring with answers and predictions that are known to be right or wrong."""

import json

import pytest

from dataset import make
from evaluation import score
from zonara.pattern_reader import read_pdf
from zonara.plan_schema import FIELDS, Document, Mention, Reading, State
from zonara.prediction import CasesPrediction, FieldPrediction, Prediction, Status


def reading(state, *mentions, **values):
    return Reading(state=state, mentions=list(mentions), **values)


def words(text, value=None, page=1):
    return Mention(text=text, page=page, boxes=[], value=value)


ABSENT = reading(State.ABSENT)
TEN = reading(State.STATED, words("10 ft", 10), value=10)
TEN_IN_INCHES = reading(State.STATED, words("120 in", 10), value=10)
FIVE = reading(State.STATED, words("5 ft", 5), value=5)
RANGE = reading(State.RANGE, words("8 to 10 ft"), low=8, high=10)
CONFLICT = reading(State.CONFLICTING, words("5 ft", 5), words("10 ft", 10))
UNREADABLE = reading(State.ILLEGIBLE, words(None))

STATUS = {State.ABSENT: Status.NOT_FOUND, State.CONFLICTING: Status.AMBIGUOUS}


def document(truth: Reading) -> Document:
    fields = {name: ABSENT for name in FIELDS} | {"rear_setback_ft": truth}
    return Document(
        id="X-1", split="practice", layout="test", pages=1, text_layer=True, conditions=[],
        fields=fields, special_cases={"state": "absent"},
    )  # fmt: skip


def prediction(found: Reading | None) -> Prediction:
    def field(one):
        if one is None:
            return FieldPrediction(status=Status.UNSUPPORTED, reason="unreadable")
        status = STATUS.get(one.state, Status.FOUND)
        return FieldPrediction(status=status, reading=one, snippets=["line"] * len(one.mentions))

    fields = {name: field(ABSENT) for name in FIELDS} | {"rear_setback_ft": field(found)}
    cases = CasesPrediction(status=Status.NOT_FOUND)
    return Prediction(reader="test", pages=1, fields=fields, special_cases=cases)


def compare(truth, found):
    rows = score.compare(document(truth), prediction(found))
    return next(row for row in rows if row.field == "rear_setback_ft")


@pytest.mark.parametrize(
    ("truth", "found", "result", "exact"),
    [
        (TEN, TEN, score.CORRECT, True),
        (TEN, TEN_IN_INCHES, score.CORRECT, False),
        (TEN, FIVE, score.WRONG, False),
        (TEN, RANGE, score.WRONG, False),
        (TEN, ABSENT, score.MISSED, False),
        (TEN, None, score.MISSED, False),
        (TEN, CONFLICT, score.DOUBTED, False),
        (RANGE, RANGE, score.CORRECT, True),
        (ABSENT, ABSENT, score.ABSENT, False),
        (ABSENT, FIVE, score.INVENTED, False),
        (ABSENT, CONFLICT, score.FALSE_ALARM, False),
        (ABSENT, None, score.FALSE_ALARM, False),
        (CONFLICT, CONFLICT, score.FLAGGED, False),
        (CONFLICT, FIVE, score.CHOSE, False),
        (CONFLICT, ABSENT, score.UNNOTICED, False),
        (UNREADABLE, None, score.FLAGGED, False),
        (UNREADABLE, FIVE, score.CHOSE, False),
        (UNREADABLE, ABSENT, score.UNNOTICED, False),
    ],
)
def test_each_kind_of_result(truth, found, result, exact):
    row = compare(truth, found)
    assert (row.result, row.exact) == (result, exact)


def test_the_same_words_on_another_page_are_not_exact():
    moved = reading(State.STATED, words("10 ft", 10, page=2), value=10)
    row = compare(TEN, moved)
    assert (row.result, row.exact) == (score.CORRECT, False)


def test_precision_and_recall():
    rows = [
        compare(TEN, TEN),
        compare(TEN, FIVE),
        compare(TEN, ABSENT),
        compare(ABSENT, FIVE),
        compare(ABSENT, ABSENT),
        compare(CONFLICT, CONFLICT),
    ]
    numbers = score.measure(rows)
    assert (numbers["precision"]["count"], numbers["precision"]["of"]) == (1, 3)
    assert (numbers["recall"]["count"], numbers["recall"]["of"]) == (1, 3)
    assert numbers["f1"] == pytest.approx(1 / 3, abs=1e-4)
    assert numbers["right_result"]["share"] == 0.5
    assert numbers["false_values"]["share"] == 0.5


def test_certain_mistakes_come_before_missing_values():
    far = compare(TEN, reading(State.STATED, words("90 ft", 90), value=90))
    near = compare(TEN, FIVE)
    invented, missed, right = compare(ABSENT, FIVE), compare(TEN, ABSENT), compare(TEN, TEN)
    assert score.worst_first([missed, near, right, invented, far]) == [far, near, invented, missed]


@pytest.fixture(scope="module")
def folder(tmp_path_factory):
    folder = tmp_path_factory.mktemp("plans") / "practice"
    make.make("practice", 4, folder)
    return folder


def test_scoring_is_repeatable_and_links_every_document(folder):
    first, second = (score.score("practice", folder, read_pdf) for _ in range(2))
    assert first == second
    _, results, rows = first
    assert len(rows) == 4 * len(FIELDS)
    assert list(results["by_document"]) == [d.id for d in score.load(folder)]
    text = score.report(results, rows)
    for name in (*FIELDS, *results["by_document"]):
        assert name in text


def test_a_changed_pdf_or_answer_file_is_refused(folder, tmp_path):
    copy = tmp_path / "practice"
    (copy / "pdfs").mkdir(parents=True)
    for file in folder.rglob("*.*"):
        (copy / file.relative_to(folder)).write_bytes(file.read_bytes())
    (copy / "SHA256SUMS").write_bytes((folder / "SHA256SUMS").read_bytes())
    assert len(score.load(copy)) == 4
    changed = next((copy / "pdfs").iterdir())
    changed.write_bytes(changed.read_bytes() + b" ")
    with pytest.raises(SystemExit, match="has changed"):
        score.load(copy)


def test_missing_data_says_how_to_make_it(tmp_path):
    with pytest.raises(SystemExit, match=r"python -m dataset\.make"):
        score.load(tmp_path)


def test_the_saved_practice_result_matches_its_predictions():
    folder = score.ROOT / "evaluation" / "baseline" / "practice"
    results = json.loads((folder / "results.json").read_text(encoding="utf-8"))
    lines = (folder / "predictions.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(line)["id"] for line in lines] == list(results["by_document"])
    assert results["documents"] == len(lines) == 20
