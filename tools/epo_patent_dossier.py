from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_bool, parse_int


class EpoPatentDossierTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "include_family": parse_bool(tool_parameters.get("include_family"), "include_family"),
            "include_legal": parse_bool(tool_parameters.get("include_legal"), "include_legal"),
            "max_legal_events": parse_int(tool_parameters.get("max_legal_events"), "max_legal_events"),
            "publication_number": tool_parameters.get("publication_number"),
        }
        yield from invoke_iprwise(self, "epo_patent_dossier", payload)
