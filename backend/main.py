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

from backend.jobfeed.feed import (
    JobSearchRequest,
    JobSearchResponse,
    PaginatedJobSearchResponse,
    get_cities,
    load,
    search,
    search_paginated,
)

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
    page: int = Query(default=1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(default=10, ge=1, le=100, description="Records per page"),
):
    """Filter jobs. Query params: city, q (role keyword), fresher (default true), page, page_size.

    Rate limit: 30 requests per minute per client IP.

    200 OK body:
    {
      "jobs": [...],
      "total": 33,
      "page": 1,
      "page_size": 10,
      "total_pages": 4,
      "query": {"city": "Pune", "role_contains": "analyst", "fresher_only": true}
    }

    429 Too Many Requests: rate limit exceeded.
    """
    result = search_paginated(
        _load_jobs(),
        city=city,
        role_contains=q,
        fresher_only=fresher,
        page=page,
        page_size=page_size,
    )
    return JSONResponse(status_code=200, content=result.to_dict())


@app.get("/cities", status_code=200)
def cities():
    """Return sorted unique cities from fresher jobs (for the city filter dropdown)."""
    city_list = get_cities(_load_jobs())
    return JSONResponse(status_code=200, content={"cities": city_list})


@app.get("/health", status_code=200)
def health():
    return {"status": "ok"}
