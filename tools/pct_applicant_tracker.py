from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_str_list


class PctApplicantTrackerTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "query": tool_parameters.get("query"),
        "slug": tool_parameters.get("slug"),
        }
        yield from invoke_iprwise(self, "pct_applicant_tracker", payload)
