"""The web API around the ten checks. Start it with: uvicorn zonara.api:app"""

import asyncio
import logging
from datetime import date

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse

from .checks import check_project, load_rulebook
from .limits import Limits
from .models import Project, Report
from .reading import MAX_BYTES, CleanReading, Reader, UnreadablePdf, clean, pdf_to_images
from .upload import PlanReading, Problem, Refused, read_upload

READ_SECONDS = 20

log = logging.getLogger("zonara")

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
    data = bytearray()
    async for chunk in request.stream():
        data += chunk
        if len(data) > MAX_BYTES:
            raise Refused(Problem.TOO_LARGE)
    try:
        async with asyncio.timeout(READ_SECONDS):
            return await run_in_threadpool(read_upload, bytes(data))
    except TimeoutError as error:
        raise Refused(Problem.TOO_SLOW) from error
    except Refused:
        raise
    except Exception as error:
        # The message of an unknown error can quote the PDF, so only its type is logged.
        log.error("plan reading failed: %s", type(error).__name__)
        raise Refused(Problem.FAILED) from None


@app.exception_handler(Refused)
async def refuse(request: Request, error: Refused) -> JSONResponse:
    content = {"detail": error.message, "problem": error.problem}
    return JSONResponse(content, error.status, {"cache-control": "no-store"})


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
