"""The web API around the ten checks. Start it with: uvicorn zonara.api:app"""

from datetime import date

from fastapi import FastAPI, HTTPException

from .checks import check_project, load_rulebook
from .models import Project, Report

RULEBOOK = load_rulebook()

app = FastAPI(
    title="Zonara",
    description="Checks a Seattle backyard-cottage project against ten zoning rules.",
)


class CheckResponse(Report):
    rules_saved_on: date


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/check")
def check(project: Project) -> CheckResponse:
    try:
        report = check_project(project, RULEBOOK)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return CheckResponse(**report.model_dump(), rules_saved_on=RULEBOOK["frozen_on"])
