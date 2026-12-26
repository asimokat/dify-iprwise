from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int, parse_int_list


class NonUseCandidatesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "classes": parse_int_list(tool_parameters.get("classes"), "classes"),
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "min_age_years": parse_int(tool_parameters.get("min_age_years"), "min_age_years"),
            "office": tool_parameters.get("office"),
            "offset": parse_int(tool_parameters.get("offset"), "offset"),
            "query": tool_parameters.get("query"),
        }
        yield from invoke_iprwise(self, "non_use_candidates", payload)
