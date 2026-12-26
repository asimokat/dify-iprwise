from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.deadline import register_answer
from tools.utils import invoke_iprwise, parse_int


class MadridMarkTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "irn": tool_parameters.get("irn"),
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "query": tool_parameters.get("query"),
        }
        yield from invoke_iprwise(self, "madrid_mark", payload, register_answer)
