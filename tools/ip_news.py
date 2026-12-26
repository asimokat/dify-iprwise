from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_bool, parse_int


class IpNewsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "language": tool_parameters.get("language"),
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "office": tool_parameters.get("office"),
            "type": tool_parameters.get("type"),
            "upcoming_only": parse_bool(tool_parameters.get("upcoming_only"), "upcoming_only"),
        }
        yield from invoke_iprwise(self, "ip_news", payload)
