from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int


class BrandExpansionsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "kind": tool_parameters.get("kind"),
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "office": tool_parameters.get("office"),
            "offset": parse_int(tool_parameters.get("offset"), "offset"),
            "query": tool_parameters.get("query"),
        }
        yield from invoke_iprwise(self, "brand_expansions", payload)
