from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_str_list


class HagueDesignsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "limit": int(tool_parameters["limit"]) if tool_parameters.get("limit") not in (None, "") else None,
        "office": tool_parameters.get("office"),
        "view": tool_parameters.get("view"),
        }
        yield from invoke_iprwise(self, "hague_designs", payload)
