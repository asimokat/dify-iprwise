from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int


class EpoPatentSearchTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "applicant": tool_parameters.get("applicant"),
            "country": tool_parameters.get("country"),
            "cql": tool_parameters.get("cql"),
            "date_from": tool_parameters.get("date_from"),
            "date_to": tool_parameters.get("date_to"),
            "inventor": tool_parameters.get("inventor"),
            "ipc": tool_parameters.get("ipc"),
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "offset": parse_int(tool_parameters.get("offset"), "offset"),
            "query": tool_parameters.get("query"),
        }
        yield from invoke_iprwise(self, "epo_patent_search", payload)
