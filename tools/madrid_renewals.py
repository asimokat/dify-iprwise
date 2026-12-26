from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int


class MadridRenewalsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "window": tool_parameters.get("window"),
        }
        yield from invoke_iprwise(self, "madrid_renewals", payload)
