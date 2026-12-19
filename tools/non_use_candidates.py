from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_str_list


class NonUseCandidatesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "classes": parse_int_list(tool_parameters.get("classes")),
        "limit": int(tool_parameters["limit"]) if tool_parameters.get("limit") not in (None, "") else None,
        "min_age_years": int(tool_parameters["min_age_years"]) if tool_parameters.get("min_age_years") not in (None, "") else None,
        "office": tool_parameters.get("office"),
        "offset": int(tool_parameters["offset"]) if tool_parameters.get("offset") not in (None, "") else None,
        "query": tool_parameters.get("query"),
        }
        yield from invoke_iprwise(self, "non_use_candidates", payload)
