"""FastAPI front-end for jobfeed.search.

Run from project root:
    uvicorn backend.main:app --reload --port 8000

Endpoints:
    GET /jobs?city=Pune&q=analyst&fresher=true   (rate limited: 30/minute per IP)
    GET /health
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from fastapi import FastAPI, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from backend.jobfeed.feed import JobSearchRequest, JobSearchResponse, load, search

app = FastAPI(title="Job Feed API", version="1.0.0")

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Rate Limiter ---
# Keyed by client IP. In-memory storage (fine for single-instance deployments).
# For multi-worker/production, swap storage_uri for Redis (e.g. "redis://localhost:6379").
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

JOBS_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"


def _load_jobs() -> list[Dict[str, Any]]:
    with open(JOBS_PATH) as f:
        return json.load(f)


@app.get("/jobs", status_code=200)
@limiter.limit("30/minute")
def list_jobs(
    request: Request,
    city: str | None = Query(default=None, description="Filter by city name"),
    q: str | None = Query(default=None, description="Role keyword to search in title"),
    fresher: bool = Query(default=True, description="Show fresher-only jobs"),
):
    """Filter jobs. Query params: city, q (role keyword), fresher (default true).

    Rate limit: 30 requests per minute per client IP.

    200 OK body:
    {
      "count": 2,
      "query": {"city": "Pune", "role_contains": "analyst", "fresher_only": true},
      "jobs": [ {id, title, company, city, experience, posted_on, url}, ... ]
    }

    429 Too Many Requests: rate limit exceeded.
    """
    req = JobSearchRequest(city=city, role_contains=q, fresher_only=fresher)
    jobs = search(_load_jobs(), city=req.city, role_contains=req.role_contains, fresher_only=req.fresher_only)
    response = JobSearchResponse(jobs=jobs, count=len(jobs), query=req)
    return JSONResponse(status_code=200, content=response.to_dict())


@app.get("/health", status_code=200)
def health():
    return {"status": "ok"}
