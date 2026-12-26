from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.deadline import ip_deadline_answer
from tools.utils import invoke_iprwise, parse_int


class IpDeadlineTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "event": tool_parameters.get("event"),
            "months": parse_int(tool_parameters.get("months"), "months"),
            "office": tool_parameters.get("office"),
            "refusal_basis": tool_parameters.get("refusal_basis"),
            "start_date": tool_parameters.get("start_date"),
            "start_date_type": tool_parameters.get("start_date_type"),
        }
        yield from invoke_iprwise(self, "ip_deadline", payload, ip_deadline_answer)
