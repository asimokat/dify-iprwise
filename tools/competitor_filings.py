from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int


class CompetitorFilingsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "query": tool_parameters.get("query"),
        }
        yield from invoke_iprwise(self, "competitor_filings", payload)
