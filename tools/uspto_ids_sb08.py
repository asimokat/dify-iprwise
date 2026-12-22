from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_object_list, parse_str_list


class UsptoIdsSb08Tool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "citations": parse_object_list(tool_parameters.get("citations"), "document_number"),
        }
        yield from invoke_iprwise(self, "uspto_ids_sb08", payload)
