from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.deadline import register_answer
from tools.utils import invoke_iprwise, parse_int


class MadridPortfolioTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "representative": tool_parameters.get("representative"),
        }
        yield from invoke_iprwise(self, "madrid_portfolio", payload, register_answer)
