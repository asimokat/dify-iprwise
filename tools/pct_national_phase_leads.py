from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_str_list


class PctNationalPhaseLeadsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "ipc": tool_parameters.get("ipc"),
        "limit": int(tool_parameters["limit"]) if tool_parameters.get("limit") not in (None, "") else None,
        "offset": int(tool_parameters["offset"]) if tool_parameters.get("offset") not in (None, "") else None,
        "query": tool_parameters.get("query"),
        "receiving_office": tool_parameters.get("receiving_office"),
        "target_office": tool_parameters.get("target_office"),
        "window_days": int(tool_parameters["window_days"]) if tool_parameters.get("window_days") not in (None, "") else None,
        }
        yield from invoke_iprwise(self, "pct_national_phase_leads", payload)
