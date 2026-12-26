from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int, parse_int_list, parse_str_list


class MadridLogoSearchTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "classes": parse_int_list(tool_parameters.get("classes"), "classes"),
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "offices": parse_str_list(tool_parameters.get("offices")),
            "scope": tool_parameters.get("scope"),
            "vienna_codes": parse_str_list(tool_parameters.get("vienna_codes")),
        }
        yield from invoke_iprwise(self, "madrid_logo_search", payload)
