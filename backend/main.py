"""FastAPI front-end for jobfeed.search.

Run from project root:
    uvicorn backend.main:app --reload --port 8000

Endpoint: GET /jobs?city=Pune&q=analyst&fresher=true
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse

from jobfeed.feed import JobSearchRequest, JobSearchResponse, load, search

app = FastAPI(title="Job Feed API", version="1.0.0")

JOBS_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


def _load_jobs() -> list[Dict[str, Any]]:
    with open(JOBS_PATH) as f:
        return json.load(f)


@app.get("/jobs", status_code=200)
def list_jobs(
    city: str | None = Query(default=None, description="Filter by city name"),
    q: str | None = Query(default=None, description="Role keyword to search in title"),
    fresher: bool = Query(default=True, description="Show fresher-only jobs"),
):
    """Filter jobs. Query params: city, q (role keyword), fresher (default true).

    200 OK body:
    {
      "count": 2,
      "query": {"city": "Pune", "role_contains": "analyst", "fresher_only": true},
      "jobs": [ {id, title, company, city, experience, posted_on, url}, ... ]
    }
    """
    req = JobSearchRequest(city=city, role_contains=q, fresher_only=fresher)
    jobs = search(_load_jobs(), city=req.city, role_contains=req.role_contains, fresher_only=req.fresher_only)
    response = JobSearchResponse(jobs=jobs, count=len(jobs), query=req)
    return JSONResponse(status_code=200, content=response.to_dict())


@app.get("/health", status_code=200)
def health():
    return {"status": "ok"}
