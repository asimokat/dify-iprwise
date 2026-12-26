from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int


class MadridTopRepresentativesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "country": tool_parameters.get("country"),
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
        }
        yield from invoke_iprwise(self, "madrid_top_representatives", payload)
