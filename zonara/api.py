"""The web API around the ten checks. Start it with: uvicorn zonara.api:app"""

from datetime import date

from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool

from .checks import check_project, load_rulebook
from .limits import Limits
from .models import Project, Report
from .pdf_text import MAX_BYTES, UnreadablePdf, read_text
from .reading import CleanReading, Reader, clean

RULEBOOK = load_rulebook()

app = FastAPI(
    title="Zonara",
    description="Checks a Seattle backyard-cottage project against ten zoning rules.",
)
app.add_middleware(Limits)
# The function that reads PDFs. While this is None, the web app hides the upload.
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
            break  # read_text explains the limit
    try:
        return await run_in_threadpool(_read, bytes(data), reader)
    except UnreadablePdf as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


def _read(data: bytes, reader: Reader) -> CleanReading:
    segments, page_count = read_text(data)
    return clean(reader(segments), page_count, RULEBOOK["needs_a_person"])
