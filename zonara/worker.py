"""Reads one PDF in a process of its own, so that a bad file can only stop this process.

The PDF comes in through standard input, and one line of JSON goes out through standard output. No
file name, path or secret is passed in. zonara/isolated.py starts this, and stops it after a while.
"""

import re
import sys
from pathlib import Path

from pydantic import BaseModel, Field

from .reading import MAX_BYTES
from .upload import PlanReading, Problem, Refused, read_upload

try:
    import resource
except ImportError:  # Windows has no such limits
    resource = None

MEMORY_MB = 400  # all memory that the process may ask for. An ordinary plan uses about 50 MB
CPU_SECONDS = 10  # an ordinary plan needs under one


class Reply(BaseModel):
    reading: PlanReading | None = None
    problem: Problem | None = None
    # Only the type of an unknown error.
    error: str | None = Field(default=None, pattern=r"^\w{1,60}$")
    memory_mb: int | None = None  # the most that was in use


def limit_this_process() -> None:
    """The operating system enforces these. A process cannot raise them again."""
    if resource is None:
        return
    for kind, most in (
        (resource.RLIMIT_AS, MEMORY_MB * 1024**2),
        (resource.RLIMIT_CPU, CPU_SECONDS),
        (resource.RLIMIT_FSIZE, 0),  # no file can be written
        (resource.RLIMIT_NOFILE, 32),
        (resource.RLIMIT_NPROC, 0),  # no other program can be started, unless this runs as root
        (resource.RLIMIT_CORE, 0),  # a crash leaves no copy of the PDF behind
    ):
        # With one more second, the system can say "too much processor time" before it kills.
        last = most + 1 if kind == resource.RLIMIT_CPU else most
        hard = resource.getrlimit(kind)[1]
        if hard != resource.RLIM_INFINITY:  # a host can have lower limits
            most, last = min(most, hard), min(last, hard)
        resource.setrlimit(kind, (most, last))


def read(data: bytes) -> Reply:
    try:
        reading = read_upload(data)
        # Never show an empty result as if the plan had been read.
        return Reply(reading=reading) if reading.has_words() else Reply(problem=Problem.NO_TEXT)
    except Refused as error:
        return Reply(problem=error.problem)
    except MemoryError:
        return Reply(problem=Problem.TOO_MUCH_MEMORY)
    except Exception as error:
        # The message can quote the PDF, so only the type is passed on.
        return Reply(problem=Problem.FAILED, error=type(error).__name__)


def _most_memory() -> int | None:
    try:
        status = Path("/proc/self/status").read_text()
    except OSError:  # only Linux has this file
        return None
    return int(re.search(r"^VmHWM:\s*(\d+) kB", status, re.MULTILINE)[1]) // 1024


def main() -> None:
    limit_this_process()  # before the first byte of the PDF
    reply = read(sys.stdin.buffer.read(MAX_BYTES + 1))
    reply.memory_mb = _most_memory()
    sys.stdout.buffer.write(reply.model_dump_json().encode())


if __name__ == "__main__":
    main()
