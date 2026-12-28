"""The web API around the ten checks. Start it with: uvicorn zonara.api:app"""

import asyncio
import json
import logging
import time
import uuid
from collections.abc import Coroutine
from datetime import date
from typing import Any

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from starlette.requests import ClientDisconnect

from .checks import check_project, load_rulebook
from .isolated import read_isolated
from .limits import Limits
from .models import Project, Report
from .reading import MAX_BYTES, CleanReading, Reader, UnreadablePdf, clean, pdf_to_images
from .upload import PlanReading, Problem, Refused, check_file
from .worker import Reply

log = logging.getLogger("zonara")
log.setLevel(logging.INFO)
if not log.hasHandlers():  # Vercel already prints every line
    log.addHandler(logging.StreamHandler())

RULEBOOK = load_rulebook()

app = FastAPI(
    title="Zonara",
    description="Checks a Seattle backyard-cottage project against ten zoning rules.",
)
app.add_middleware(Limits)
# The AI model that reads PDFs. While this is None, the web app hides the upload.
app.state.reader = None


class CheckResponse(Report):
    rules_saved_on: date


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/features")
def features(request: Request) -> dict[str, bool]:
    return {"pdf_reading": request.app.state.reader is not None}


@app.post("/check")
def check(project: Project) -> CheckResponse:
    try:
        report = check_project(project, RULEBOOK)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return CheckResponse(**report.model_dump(), rules_saved_on=RULEBOOK["frozen_on"])


@app.post("/plan")
async def plan(request: Request, response: Response) -> PlanReading:
    """Find the values in a plan PDF sent as the request body, each with its place on the page.
    Nothing is saved. The user compares every value with the PDF before any check."""
    response.headers["cache-control"] = "no-store"
    started = time.monotonic()
    request_id = uuid.uuid4().hex[:12]
    response.headers["x-request-id"] = request_id
    data = bytearray()
    reply = Reply(problem=Problem.FAILED)
    try:
        async for chunk in request.stream():
            data += chunk
            if len(data) > MAX_BYTES:
                raise Refused(Problem.TOO_LARGE)
        check_file(data)
        reply = await _while_connected(request, read_isolated(bytes(data)))
        if reply.problem:
            raise Refused(reply.problem)
        return reply.reading
    except Refused as error:
        error.request_id = request_id
        reply.problem = error.problem
        raise
    except ClientDisconnect:
        reply = Reply(error="Disconnected")
        raise
    except Exception as error:
        # The message of an unknown error can quote the PDF, so only its type is kept.
        reply = Reply(problem=Problem.FAILED, error=type(error).__name__)
        refused = Refused(Problem.FAILED)
        refused.request_id = request_id
        raise refused from None
    finally:
        # One line for each PDF. Never its text, its name or a value from it.
        line = {
            "event": "plan",
            "request_id": request_id,
            "outcome": reply.problem or ("read" if reply.reading else "cancelled"),
            "error": reply.error,
            "seconds": round(time.monotonic() - started, 2),
            "bytes": len(data),
            "pages": reply.reading.prediction.pages if reply.reading else None,
            "memory_mb": reply.memory_mb,
        }
        log.info(json.dumps(line))


async def _while_connected(request: Request, work: Coroutine[Any, Any, Reply]) -> Reply:
    """Stop the work when the visitor leaves, so that old uploads cannot fill the server."""
    reading = asyncio.create_task(work)
    leaving = asyncio.create_task(_left(request))
    try:
        await asyncio.wait({reading, leaving}, return_when=asyncio.FIRST_COMPLETED)
        if not reading.done():
            raise ClientDisconnect
        return await reading
    finally:
        reading.cancel()
        leaving.cancel()
        await asyncio.gather(reading, leaving, return_exceptions=True)


async def _left(request: Request) -> None:
    while (await request.receive())["type"] != "http.disconnect":
        pass


@app.exception_handler(Refused)
async def refuse(request: Request, error: Refused) -> JSONResponse:
    content = {"detail": error.message, "problem": error.problem}
    headers = {"cache-control": "no-store", "x-request-id": error.request_id}
    if error.problem == Problem.BUSY:
        headers["retry-after"] = "60"
    return JSONResponse(content, error.status, headers)


@app.exception_handler(ClientDisconnect)
async def nobody_is_waiting(request: Request, error: ClientDisconnect) -> Response:
    return Response(status_code=499)


@app.post("/read")
async def read(request: Request) -> CleanReading:
    """Read a PDF sent as the request body. The user confirms the result before any check."""
    reader: Reader | None = request.app.state.reader
    if reader is None:
        raise HTTPException(status_code=503, detail="PDF reading is not available yet.")

    data = bytearray()
    async for chunk in request.stream():
        data += chunk
        if len(data) > MAX_BYTES:
            break  # pdf_to_images explains the limit
    try:
        return await run_in_threadpool(_read, bytes(data), reader)
    except UnreadablePdf as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


def _read(data: bytes, reader: Reader) -> CleanReading:
    images = pdf_to_images(data)
    return clean(reader(images), len(images), RULEBOOK["needs_a_person"])
