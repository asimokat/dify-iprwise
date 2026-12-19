from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_str_list


class IpDeadlineTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "event": tool_parameters.get("event"),
        "months": int(tool_parameters["months"]) if tool_parameters.get("months") not in (None, "") else None,
        "office": tool_parameters.get("office"),
        "start_date": tool_parameters.get("start_date"),
        }
        yield from invoke_iprwise(self, "ip_deadline", payload)
