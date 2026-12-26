from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int


class FindAttorneysTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "city": tool_parameters.get("city"),
            "country": tool_parameters.get("country"),
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "offset": parse_int(tool_parameters.get("offset"), "offset"),
            "practice": tool_parameters.get("practice"),
        }
        yield from invoke_iprwise(self, "find_attorneys", payload)
