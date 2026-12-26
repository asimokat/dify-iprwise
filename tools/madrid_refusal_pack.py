from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.deadline import refusal_pack_answer, refusal_request
from tools.utils import invoke_iprwise, parse_terms


class MadridRefusalPackTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "irn": tool_parameters.get("irn"),
            "notification_date": tool_parameters.get("notification_date"),
            "office": tool_parameters.get("office"),
            "refused_terms": parse_terms(tool_parameters.get("refused_terms")),
            "target_language": tool_parameters.get("target_language"),
        }
        yield from invoke_iprwise(self, "madrid_refusal_pack", payload, refusal_pack_answer, refusal_request)
