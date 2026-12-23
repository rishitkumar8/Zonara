"""Score a reading against the facts that a made-up PDF really shows."""

from pydantic import BaseModel, ValidationError

from .models import Project
from .reading import CleanReading


class ReadingScore(BaseModel):
    correct: list[str] = []
    wrong: list[str] = []
    missed: list[str] = []  # the PDF shows it, but it was not read
    invented: list[str] = []  # it was read, but the PDF does not show it

    @property
    def share_correct(self) -> float:
        """Correct facts out of all facts that the PDF shows."""
        shown = len(self.correct) + len(self.wrong) + len(self.missed)
        return len(self.correct) / shown


def score_reading(reading: CleanReading, truth: dict) -> ReadingScore:
    """Compare every fact. `truth` is the `facts` entry from the test set."""
    expected = Project(**truth)
    read = {fact: item.value for fact, item in reading.facts.items()}
    if reading.special_cases is not None:
        read["special_cases"] = reading.special_cases

    score = ReadingScore()
    for fact in Project.model_fields:
        shown = getattr(expected, fact) is not None
        if fact not in read:
            if shown:
                score.missed.append(fact)
        elif not shown:
            score.invented.append(fact)
        elif _parse(fact, read[fact]) == _normal(getattr(expected, fact)):
            score.correct.append(fact)
        else:
            score.wrong.append(fact)
    return score


def _parse(fact: str, value):
    try:
        return _normal(getattr(Project(**{fact: value}), fact))
    except ValidationError:
        return None


def _normal(value):
    return sorted(value) if isinstance(value, list) else value
