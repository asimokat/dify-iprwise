from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_str_list


class MadridGoodsServicesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "class": int(tool_parameters["class"]) if tool_parameters.get("class") not in (None, "") else None,
        "language": tool_parameters.get("language"),
        "office": tool_parameters.get("office"),
        "terms": parse_str_list(tool_parameters.get("terms")),
        }
        yield from invoke_iprwise(self, "madrid_goods_services", payload)
