from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int


class UsptoTrademarkStatusTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "kind": tool_parameters.get("kind"),
            "max_events": parse_int(tool_parameters.get("max_events"), "max_events"),
            "number": tool_parameters.get("number"),
        }
        yield from invoke_iprwise(self, "uspto_trademark_status", payload)
