from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int


class OpenTasksTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "category": tool_parameters.get("category"),
            "country": tool_parameters.get("country"),
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
        }
        yield from invoke_iprwise(self, "open_tasks", payload)
