from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.deadline import register_answer
from tools.utils import invoke_iprwise, parse_bool, parse_int


class MadridRefusalsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "class": parse_int(tool_parameters.get("class"), "class"),
            "include_closed": parse_bool(tool_parameters.get("include_closed"), "include_closed"),
            "include_expired": parse_bool(tool_parameters.get("include_expired"), "include_expired"),
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "min_designations": parse_int(tool_parameters.get("min_designations"), "min_designations"),
            "office": tool_parameters.get("office"),
            "origin_office": tool_parameters.get("origin_office"),
            "type": tool_parameters.get("type"),
        }
        yield from invoke_iprwise(self, "madrid_refusals", payload, register_answer)
