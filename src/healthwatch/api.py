import os
from dataclasses import asdict

from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

from healthwatch.checker import check
from healthwatch.config import Target
from healthwatch.storage import append_result, load_results
from healthwatch.summary import summarize

RESULTS_PATH = os.environ.get("HEALTHWATCH_RESULTS", "data/results.jsonl")

app = FastAPI(title="healthwatch", description="Service uptime monitor API")


class CheckRequest(BaseModel):
    name: str = Field(min_length=1)
    url: str = Field(pattern=r"^https?://")
    timeout: float = Field(5.0, gt=0, le=30)


@app.get("/health")
def health() -> dict:
    """Is the API itself alive?"""
    return {"status": "ok", "version": "0.1"}


@app.get("/results")
def get_results(limit: int = Query(50, ge=1, le=500)) -> list[dict]:
    """Return the most recent saved check results."""
    results = load_results(RESULTS_PATH)
    return results[-limit:]


@app.get("/summary")
def get_summary() -> list[dict]:
    """Per-target check counts, failures and average latency."""
    return summarize(load_results(RESULTS_PATH))


@app.post("/check")
def run_check(request: CheckRequest) -> dict:
    """Check one URL now, save the result, and return it."""
    target = Target(name=request.name, url=request.url, timeout=request.timeout)
    result = check(target)
    append_result(result, RESULTS_PATH)
    return asdict(result)