from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int


class PctNationalPhaseLeadsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "ipc": tool_parameters.get("ipc"),
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "offset": parse_int(tool_parameters.get("offset"), "offset"),
            "query": tool_parameters.get("query"),
            "receiving_office": tool_parameters.get("receiving_office"),
            "target_office": tool_parameters.get("target_office"),
            "window_days": parse_int(tool_parameters.get("window_days"), "window_days"),
        }
        yield from invoke_iprwise(self, "pct_national_phase_leads", payload)
