from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_str_list


class MadridOfficeLeadsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "change_type": tool_parameters.get("change_type"),
        "kind": tool_parameters.get("kind"),
        "limit": int(tool_parameters["limit"]) if tool_parameters.get("limit") not in (None, "") else None,
        "list": tool_parameters.get("list"),
        "query": tool_parameters.get("query"),
        "status": tool_parameters.get("status"),
        }
        yield from invoke_iprwise(self, "madrid_office_leads", payload)
