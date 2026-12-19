from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_str_list


class EpoPatentDossierTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "include_family": bool(tool_parameters["include_family"]) if tool_parameters.get("include_family") not in (None, "") else None,
        "include_legal": bool(tool_parameters["include_legal"]) if tool_parameters.get("include_legal") not in (None, "") else None,
        "max_legal_events": int(tool_parameters["max_legal_events"]) if tool_parameters.get("max_legal_events") not in (None, "") else None,
        "publication_number": tool_parameters.get("publication_number"),
        }
        yield from invoke_iprwise(self, "epo_patent_dossier", payload)
