"""Keeps recent answers in memory, so that the same question is not sent to the city twice."""

import time
from collections import OrderedDict
from collections.abc import Callable, Hashable
from threading import Lock
from typing import Any

SECONDS = 60 * 60  # the city updates addresses once a day, and lots every three months
MOST = 500  # answers. The oldest one goes first


class Keep:
    """Only answers are kept. An error is raised again and asked again, never remembered."""

    def __init__(self, clock: Callable[[], float] = time.monotonic):
        self.clock = clock
        self.answers: OrderedDict[Hashable, tuple[float, Any]] = OrderedDict()
        self.lock = Lock()

    def get(self, question: Hashable, answer: Callable[[], Any]) -> tuple[Any, bool]:
        """The answer, and whether it was kept from before."""
        with self.lock:
            until, kept = self.answers.get(question, (0.0, None))
            if self.clock() < until:
                return kept, True
        new = answer()
        with self.lock:
            self.answers[question] = (self.clock() + SECONDS, new)
            self.answers.move_to_end(question)
            while len(self.answers) > MOST:
                self.answers.popitem(last=False)
        return new, False
