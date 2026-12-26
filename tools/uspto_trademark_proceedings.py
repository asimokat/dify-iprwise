from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int


class UsptoTrademarkProceedingsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "category": tool_parameters.get("category"),
            "date_from": tool_parameters.get("date_from"),
            "date_to": tool_parameters.get("date_to"),
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "mark": tool_parameters.get("mark"),
            "offset": parse_int(tool_parameters.get("offset"), "offset"),
            "query": tool_parameters.get("query"),
            "registration_number": tool_parameters.get("registration_number"),
            "serial_number": tool_parameters.get("serial_number"),
        }
        yield from invoke_iprwise(self, "uspto_trademark_proceedings", payload)
