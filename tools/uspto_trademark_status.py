from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_str_list


class UsptoTrademarkStatusTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "kind": tool_parameters.get("kind"),
        "max_events": int(tool_parameters["max_events"]) if tool_parameters.get("max_events") not in (None, "") else None,
        "number": tool_parameters.get("number"),
        }
        yield from invoke_iprwise(self, "uspto_trademark_status", payload)
