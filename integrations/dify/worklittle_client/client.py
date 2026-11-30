from typing import Any
from urllib.parse import quote

import requests

API_BASE = "https://api.worklittle.com"
TIMEOUT_SECONDS = 30


class WorklittleError(Exception):
    def __init__(self, message: str, status: int | None = None, code: str | None = None):
        super().__init__(message)
        self.status = status
        self.code = code


class WorklittleClient:
    def __init__(self, api_key: str):
        key = (api_key or "").strip()
        if key.lower().startswith("bearer "):
            key = key[7:].strip()
        if not key:
            raise WorklittleError("A Worklittle API key is required.", 401, "UNAUTHORIZED")
        self._headers = {
            "Authorization": f"Bearer {key}",
            "Accept": "application/json",
            "User-Agent": "worklittle-dify-plugin/0.1.0",
        }

    def search_jobs(self, params: dict[str, Any]) -> dict[str, Any]:
        clean = {k: v for k, v in params.items() if v not in (None, "")}
        return self._get("/jobs", clean)

    def get_job(self, job_id: str) -> dict[str, Any]:
        return self._get(f"/jobs/{quote(job_id.strip(), safe='')}", None)

    def _get(self, path: str, params: dict[str, Any] | None) -> dict[str, Any]:
        try:
            resp = requests.get(API_BASE + path, params=params, headers=self._headers, timeout=TIMEOUT_SECONDS)
        except requests.RequestException as e:
            raise WorklittleError(f"Could not reach the Worklittle API: {type(e).__name__}") from e
        try:
            body = resp.json()
        except ValueError:
            body = None
        if resp.ok and isinstance(body, dict):
            return body
        err = body.get("error") if isinstance(body, dict) and isinstance(body.get("error"), dict) else {}
        code = err.get("code")
        if resp.status_code == 401:
            message = "The Worklittle API key is missing or invalid."
        elif resp.status_code == 403:
            message = err.get("message") or "This API key needs the jobs:read permission."
        else:
            message = err.get("message") or f"Worklittle API returned HTTP {resp.status_code}."
        raise WorklittleError(message, resp.status_code, code)


def format_job_line(job: dict[str, Any]) -> str:
    company = (job.get("company") or {}).get("name") or "Unknown company"
    parts = [f"{job.get('title', 'Untitled')} at {company}"]
    locations = job.get("locations") or []
    if locations:
        extra = len(locations) - 1
        parts.append(locations[0] + (f" (+{extra} more)" if extra > 0 else ""))
    if job.get("workplace_type"):
        parts.append(str(job["workplace_type"]).replace("_", "-"))
    salary = (job.get("salary") or {}).get("display")
    if salary:
        parts.append(salary)
    line = " | ".join(parts)
    return f"- {line}\n  id: {job.get('id')}\n  {job.get('apply_url', '')}"
