from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int


class HagueDesignsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "office": tool_parameters.get("office"),
            "view": tool_parameters.get("view"),
        }
        yield from invoke_iprwise(self, "hague_designs", payload)
