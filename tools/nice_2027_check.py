from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.fields import nice_2027_answer
from tools.utils import invoke_iprwise, parse_terms


class Nice2027CheckTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "terms": parse_terms(tool_parameters.get("terms")),
        }
        yield from invoke_iprwise(self, "nice_2027_check", payload, nice_2027_answer)
