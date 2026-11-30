from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from worklittle_client import WorklittleClient, WorklittleError, format_job_line

WORKPLACE_TYPES = {"remote", "hybrid", "on_site"}
EMPLOYMENT_TYPES = {"full_time", "part_time", "contract", "internship", "temporary"}


def _int(value: Any, default: int | None, low: int, high: int) -> int | None:
    try:
        n = int(float(value))
    except (TypeError, ValueError):
        return default
    return max(low, min(high, n))


class SearchJobsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        workplace = (tool_parameters.get("workplace_type") or "").strip()
        employment = (tool_parameters.get("employment_type") or "").strip()
        params = {
            "q": (tool_parameters.get("query") or "").strip(),
            "location": (tool_parameters.get("location") or "").strip(),
            "workplace_type": workplace if workplace in WORKPLACE_TYPES else None,
            "employment_type": employment if employment in EMPLOYMENT_TYPES else None,
            "posted_within_days": _int(tool_parameters.get("posted_within_days"), None, 1, 365),
            "limit": _int(tool_parameters.get("limit"), 10, 1, 50),
        }
        try:
            result = WorklittleClient(self.runtime.credentials.get("api_key", "")).search_jobs(params)
        except WorklittleError as e:
            yield self.create_text_message(f"Worklittle search failed: {e}")
            return

        jobs = result.get("data") or []
        total = (result.get("meta") or {}).get("total")
        if not jobs:
            yield self.create_text_message("No open jobs matched this search.")
        else:
            header = f"Found {total} matching jobs. Showing {len(jobs)}:" if total else f"Showing {len(jobs)} jobs:"
            yield self.create_text_message(header + "\n" + "\n".join(format_job_line(j) for j in jobs))
        yield self.create_json_message(result)
