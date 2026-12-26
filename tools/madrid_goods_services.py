from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int, parse_terms


class MadridGoodsServicesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "class": parse_int(tool_parameters.get("class"), "class"),
            "language": tool_parameters.get("language"),
            "office": tool_parameters.get("office"),
            "terms": parse_terms(tool_parameters.get("terms")),
        }
        yield from invoke_iprwise(self, "madrid_goods_services", payload)
