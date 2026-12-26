from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.fields import official_fees_answer
from tools.utils import invoke_iprwise, parse_bool, parse_int, parse_str_list


class OfficialFeesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "classes": parse_int(tool_parameters.get("classes"), "classes"),
            "color_mark": parse_bool(tool_parameters.get("color_mark"), "color_mark"),
            "madrid": parse_bool(tool_parameters.get("madrid"), "madrid"),
            "offices": parse_str_list(tool_parameters.get("offices")),
            "origin_agreement_state": parse_bool(tool_parameters.get("origin_agreement_state"), "origin_agreement_state"),
        }
        yield from invoke_iprwise(self, "official_fees", payload, official_fees_answer)
