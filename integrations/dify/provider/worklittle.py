from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from worklittle_client import WorklittleClient, WorklittleError


class WorklittleProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        try:
            WorklittleClient(credentials.get("api_key", "")).search_jobs({"limit": 1})
        except WorklittleError as e:
            raise ToolProviderCredentialValidationError(str(e)) from e
