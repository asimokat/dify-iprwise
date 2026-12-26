from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_bool, parse_int


class UsptoPatentDossierTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "include_assignments": parse_bool(tool_parameters.get("include_assignments"), "include_assignments"),
            "include_continuity": parse_bool(tool_parameters.get("include_continuity"), "include_continuity"),
            "include_documents": parse_bool(tool_parameters.get("include_documents"), "include_documents"),
            "include_transactions": parse_bool(tool_parameters.get("include_transactions"), "include_transactions"),
            "max_transactions": parse_int(tool_parameters.get("max_transactions"), "max_transactions"),
            "number": tool_parameters.get("number"),
        }
        yield from invoke_iprwise(self, "uspto_patent_dossier", payload)
