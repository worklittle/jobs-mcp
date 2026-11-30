from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from worklittle_client import WorklittleClient, WorklittleError

# Keep long descriptions from flooding the model context; the JSON message still has the full text.
MAX_TEXT_CHARS = 6000


class GetJobDetailsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        job_id = (tool_parameters.get("job_id") or "").strip()
        if not job_id:
            yield self.create_text_message("A job id from Search Jobs is required.")
            return
        try:
            job = WorklittleClient(self.runtime.credentials.get("api_key", "")).get_job(job_id)
        except WorklittleError as e:
            if e.status == 404:
                yield self.create_text_message(f"No job found with id {job_id}.")
            else:
                yield self.create_text_message(f"Worklittle request failed: {e}")
            return

        company = (job.get("company") or {}).get("name") or "Unknown company"
        lines = [f"{job.get('title', 'Untitled')} at {company}"]
        if job.get("locations"):
            lines.append("Locations: " + ", ".join(job["locations"]))
        for key, label in (
            ("workplace_type", "Workplace"),
            ("employment_type", "Type"),
            ("seniority_level", "Level"),
        ):
            if job.get(key):
                lines.append(f"{label}: {str(job[key]).replace('_', ' ')}")
        salary = (job.get("salary") or {}).get("display")
        if salary:
            lines.append(f"Pay: {salary}")
        if job.get("posted_at"):
            lines.append(f"Posted: {job['posted_at']}")
        if job.get("closed_at"):
            lines.append("This job is closed.")
        lines.append(f"Posting: {job.get('apply_url', '')}")
        body = (job.get("description_text") or job.get("job_summary") or "").strip()
        if body:
            if len(body) > MAX_TEXT_CHARS:
                body = body[:MAX_TEXT_CHARS].rstrip() + "..."
            lines.append("")
            lines.append(body)
        yield self.create_text_message("\n".join(lines))
        yield self.create_json_message(job)
