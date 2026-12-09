"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}


@dataclass(frozen=True)
class JobSearchRequest:
    """Request DTO for job search. Keeps the HTTP layer decoupled from the filter."""
    city: Optional[str] = None
    role_contains: Optional[str] = None
    fresher_only: bool = True


@dataclass(frozen=True)
class JobSearchResponse:
    """Response DTO for job search. Single serialization shape for the /jobs endpoint."""
    jobs: List[Dict[str, Any]]
    count: int
    query: JobSearchRequest

    def to_dict(self) -> Dict[str, Any]:
        return {
            "count": self.count,
            "query": asdict(self.query),
            "jobs": self.jobs,
        }


@dataclass(frozen=True)
class PaginatedJobSearchResponse:
    """Paginated response DTO. Includes total count and page metadata."""
    jobs: List[Dict[str, Any]]
    total: int
    page: int
    page_size: int
    total_pages: int
    query: JobSearchRequest

    def to_dict(self) -> Dict[str, Any]:
        return {
            "jobs": self.jobs,
            "total": self.total,
            "page": self.page,
            "page_size": self.page_size,
            "total_pages": self.total_pages,
            "query": asdict(self.query),
        }


def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (j["company"].strip().lower(), 
             j["title"].strip().lower(), 
             j["city"].strip().lower())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def _matches(job: Dict[str, Any], req: JobSearchRequest) -> bool:
    """Single filter predicate: city, role substring, fresher status in one pass."""
    if req.city and normalize_city(job["city"]) != normalize_city(req.city):
        return False
    if req.role_contains and req.role_contains.lower() not in job["title"].lower():
        return False
    if req.fresher_only and not is_fresher(job):
        return False
    return True


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city, role, and fresher status (newest first).

    Accepts plain arguments (backward compatible) and returns a list of jobs,
    while internally using the Request/Response DTOs so the HTTP layer never
    touches the filter logic directly.
    """
    req = JobSearchRequest(city=city, role_contains=role_contains, fresher_only=fresher_only)
    filtered = [dict(j, city=normalize_city(j["city"])) for j in jobs if _matches(j, req)]
    filtered.sort(key=lambda j: j.get("posted_on", ""), reverse=True)
    return JobSearchResponse(jobs=filtered, count=len(filtered), query=req).jobs


def search_paginated(jobs, city=None, role_contains=None, fresher_only=True, page=1, page_size=10):
    """Filter jobs and return a paginated slice.

    Returns a PaginatedJobSearchResponse with total count, page metadata,
    and only the jobs for the requested page.
    """
    req = JobSearchRequest(city=city, role_contains=role_contains, fresher_only=fresher_only)
    filtered = [dict(j, city=normalize_city(j["city"])) for j in jobs if _matches(j, req)]
    filtered.sort(key=lambda j: j.get("posted_on", ""), reverse=True)

    total = len(filtered)
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    start = (page - 1) * page_size
    end = start + page_size
    paginated_jobs = filtered[start:end] if start < total else []

    return PaginatedJobSearchResponse(
        jobs=paginated_jobs,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        query=req,
    )


def get_cities(jobs):
    """Return sorted unique cities from fresher jobs (deduped + normalized)."""
    fresher_jobs = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]
    return sorted({j["city"] for j in fresher_jobs})