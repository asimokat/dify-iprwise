from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_str_list


class IpNewsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "language": tool_parameters.get("language"),
        "limit": int(tool_parameters["limit"]) if tool_parameters.get("limit") not in (None, "") else None,
        "office": tool_parameters.get("office"),
        "type": tool_parameters.get("type"),
        "upcoming_only": bool(tool_parameters["upcoming_only"]) if tool_parameters.get("upcoming_only") not in (None, "") else None,
        }
        yield from invoke_iprwise(self, "ip_news", payload)
