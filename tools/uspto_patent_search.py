from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int


class UsptoPatentSearchTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "applicant": tool_parameters.get("applicant"),
            "application_number": tool_parameters.get("application_number"),
            "cpc": tool_parameters.get("cpc"),
            "date_from": tool_parameters.get("date_from"),
            "date_to": tool_parameters.get("date_to"),
            "inventor": tool_parameters.get("inventor"),
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "offset": parse_int(tool_parameters.get("offset"), "offset"),
            "patent_number": tool_parameters.get("patent_number"),
            "query": tool_parameters.get("query"),
            "status": tool_parameters.get("status"),
        }
        yield from invoke_iprwise(self, "uspto_patent_search", payload)
