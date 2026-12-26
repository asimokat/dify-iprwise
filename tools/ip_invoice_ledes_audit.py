from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int, parse_number


class IpInvoiceLedesAuditTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
            "agent_ref": tool_parameters.get("agent_ref"),
            "billed_official_fee": parse_number(tool_parameters.get("billed_official_fee"), "billed_official_fee"),
            "classes": parse_int(tool_parameters.get("classes"), "classes"),
            "client_ref": tool_parameters.get("client_ref"),
            "currency": tool_parameters.get("currency"),
            "disbursements": parse_number(tool_parameters.get("disbursements"), "disbursements"),
            "invoice_date": tool_parameters.get("invoice_date"),
            "invoice_number": tool_parameters.get("invoice_number"),
            "mark_or_title": tool_parameters.get("mark_or_title"),
            "office": tool_parameters.get("office"),
            "professional_fee": parse_number(tool_parameters.get("professional_fee"), "professional_fee"),
            "tariff_option": tool_parameters.get("tariff_option"),
        }
        yield from invoke_iprwise(self, "ip_invoice_ledes_audit", payload)
