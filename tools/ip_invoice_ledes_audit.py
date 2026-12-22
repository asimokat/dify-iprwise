from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.utils import invoke_iprwise, parse_int_list, parse_str_list


class IpInvoiceLedesAuditTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        payload = {
        "agent_ref": tool_parameters.get("agent_ref"),
        "billed_official_fee": float(tool_parameters["billed_official_fee"]) if tool_parameters.get("billed_official_fee") not in (None, "") else None,
        "classes": int(tool_parameters["classes"]) if tool_parameters.get("classes") not in (None, "") else None,
        "client_ref": tool_parameters.get("client_ref"),
        "currency": tool_parameters.get("currency"),
        "disbursements": float(tool_parameters["disbursements"]) if tool_parameters.get("disbursements") not in (None, "") else None,
        "invoice_date": tool_parameters.get("invoice_date"),
        "invoice_number": tool_parameters.get("invoice_number"),
        "mark_or_title": tool_parameters.get("mark_or_title"),
        "office": tool_parameters.get("office"),
        "professional_fee": float(tool_parameters["professional_fee"]) if tool_parameters.get("professional_fee") not in (None, "") else None,
        "tariff_option": tool_parameters.get("tariff_option"),
        }
        yield from invoke_iprwise(self, "ip_invoice_ledes_audit", payload)
