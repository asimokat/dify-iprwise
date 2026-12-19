from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_str_list


class UsptoPatentDossierTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "include_assignments": bool(tool_parameters["include_assignments"]) if tool_parameters.get("include_assignments") not in (None, "") else None,
        "include_continuity": bool(tool_parameters["include_continuity"]) if tool_parameters.get("include_continuity") not in (None, "") else None,
        "include_documents": bool(tool_parameters["include_documents"]) if tool_parameters.get("include_documents") not in (None, "") else None,
        "include_transactions": bool(tool_parameters["include_transactions"]) if tool_parameters.get("include_transactions") not in (None, "") else None,
        "max_transactions": int(tool_parameters["max_transactions"]) if tool_parameters.get("max_transactions") not in (None, "") else None,
        "number": tool_parameters.get("number"),
        }
        yield from invoke_iprwise(self, "uspto_patent_dossier", payload)
