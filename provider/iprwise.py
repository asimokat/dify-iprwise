from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools.utils import IPRwiseAPIError, validate_api_key


class IprwiseProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        api_key = credentials.get("iprwise_api_key", "")
        try:
            validate_api_key(api_key)
        except IPRwiseAPIError as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from exc
