from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int


class GoodsServicesTermsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "class": parse_int(tool_parameters.get("class"), "class"),
            "limit": parse_int(tool_parameters.get("limit"), "limit"),
            "office": tool_parameters.get("office"),
        }
        yield from invoke_iprwise(self, "goods_services_terms", payload)
