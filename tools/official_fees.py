from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_str_list


class OfficialFeesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "classes": int(tool_parameters["classes"]) if tool_parameters.get("classes") not in (None, "") else None,
        "color_mark": bool(tool_parameters["color_mark"]) if tool_parameters.get("color_mark") not in (None, "") else None,
        "madrid": bool(tool_parameters["madrid"]) if tool_parameters.get("madrid") not in (None, "") else None,
        "offices": parse_str_list(tool_parameters.get("offices")),
        "origin_agreement_state": bool(tool_parameters["origin_agreement_state"]) if tool_parameters.get("origin_agreement_state") not in (None, "") else None,
        }
        yield from invoke_iprwise(self, "official_fees", payload)
