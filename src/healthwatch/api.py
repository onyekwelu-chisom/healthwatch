import os

from fastapi import FastAPI, Query

from healthwatch.storage import load_results

from healthwatch.summary import summarize

RESULTS_PATH = os.environ.get("HEALTHWATCH_RESULTS", "data/results.jsonl")

app = FastAPI(title="healthwatch", description="Service uptime monitor API")


@app.get("/health")
def health() -> dict:
    """Is the API itself alive?"""
    return {"status": "ok"}


@app.get("/results")
def get_results(limit: int = Query(50, ge=1, le=500)) -> list[dict]:
    """Return the most recent saved check results."""
    results = load_results(RESULTS_PATH)
    return results[-limit:]


@app.get("/summary")
def get_summary() -> list[dict]:
    """Per-target check counts, failures and average latency."""
    return summarize(load_results(RESULTS_PATH))