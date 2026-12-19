from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_str_list


class MadridRefusalsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "class": int(tool_parameters["class"]) if tool_parameters.get("class") not in (None, "") else None,
        "include_closed": bool(tool_parameters["include_closed"]) if tool_parameters.get("include_closed") not in (None, "") else None,
        "include_expired": bool(tool_parameters["include_expired"]) if tool_parameters.get("include_expired") not in (None, "") else None,
        "limit": int(tool_parameters["limit"]) if tool_parameters.get("limit") not in (None, "") else None,
        "min_designations": int(tool_parameters["min_designations"]) if tool_parameters.get("min_designations") not in (None, "") else None,
        "office": tool_parameters.get("office"),
        "origin_office": tool_parameters.get("origin_office"),
        "type": tool_parameters.get("type"),
        }
        yield from invoke_iprwise(self, "madrid_refusals", payload)
