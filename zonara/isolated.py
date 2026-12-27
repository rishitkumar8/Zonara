"""Runs zonara/worker.py for each PDF, and stops it when it takes too long or nobody is waiting."""

import asyncio
import contextlib
import os
import signal
import sys
from pathlib import Path

from pydantic import ValidationError

from .upload import Problem
from .worker import Reply

SECONDS = 20  # from start to reply, by the clock
WAIT_SECONDS = 10  # for another PDF to finish
MAX_WORKERS = 2  # at the same time, in one copy of the API
MAX_REPLY_BYTES = 4 * 1024 * 1024  # Vercel sends at most 4.5 MB

WORKER = [sys.executable, "-B", "-P", "-m", "zonara.worker"]  # nothing here comes from a user
KEPT = ("LD_LIBRARY_PATH", "SYSTEMROOT")  # Python needs them to start on some computers

_slots = asyncio.Semaphore(MAX_WORKERS)


async def read_isolated(data: bytes) -> Reply:
    """Always gives a reply. Whatever happens, the process has ended when this returns."""
    try:
        async with asyncio.timeout(WAIT_SECONDS):
            await _slots.acquire()
    except TimeoutError:
        return Reply(problem=Problem.BUSY)
    try:
        async with asyncio.timeout(SECONDS):
            return await _run(data)
    except TimeoutError:
        return Reply(problem=Problem.TOO_SLOW)
    finally:
        _slots.release()


async def _run(data: bytes) -> Reply:
    process = await asyncio.create_subprocess_exec(
        *WORKER,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL,  # an error message can quote the PDF
        env=_environment(),
        start_new_session=True,  # so that anything it starts can be stopped with it
    )
    try:
        _, output = await asyncio.gather(_send(process, data), _receive(process))
        if len(output) > MAX_REPLY_BYTES:
            return Reply(problem=Problem.CRASHED, error="ReplyTooLarge")
        status = await process.wait()
    finally:
        await _stop(process)

    if status == -getattr(signal, "SIGXCPU", 0) and status:
        return Reply(problem=Problem.TOO_SLOW, error="CpuLimit")
    if status:
        return Reply(problem=Problem.CRASHED, error=_name(status))
    try:
        # The worker handled an unknown file, so its reply is checked like any other input.
        reply = Reply.model_validate_json(output)
    except ValidationError:
        return Reply(problem=Problem.CRASHED, error="InvalidReply")
    if (reply.reading is None) == (reply.problem is None):
        return Reply(problem=Problem.CRASHED, error="InvalidReply")
    return reply


def _environment() -> dict[str, str]:
    """Only what Python needs to start. The keys and settings of the API stay out of the worker."""
    kept = {name: os.environ[name] for name in KEPT if name in os.environ}
    folders = [str(Path(__file__).parent.parent), *(os.path.abspath(path) for path in sys.path)]
    return {**kept, "PYTHONPATH": os.pathsep.join(folders), "PYTHONUTF8": "1"}


async def _send(process: asyncio.subprocess.Process, data: bytes) -> None:
    # A worker that stops early closes the pipe. Its exit status says what happened.
    with contextlib.suppress(BrokenPipeError, ConnectionResetError):
        process.stdin.write(data)
        await process.stdin.drain()
        process.stdin.close()


async def _receive(process: asyncio.subprocess.Process) -> bytes:
    output = bytearray()
    while len(output) <= MAX_REPLY_BYTES and (chunk := await process.stdout.read(65536)):
        output += chunk
    return bytes(output)


async def _stop(process: asyncio.subprocess.Process) -> None:
    if process.returncode is not None:
        return
    with contextlib.suppress(ProcessLookupError):
        if hasattr(os, "killpg"):
            os.killpg(process.pid, signal.SIGKILL)
        else:
            process.kill()
    while await process.stdout.read(65536):  # what was already on its way
        pass
    await process.wait()


def _name(status: int) -> str:
    try:
        return signal.Signals(-status).name
    except ValueError:
        return f"Exit{abs(status)}"
