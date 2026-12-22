from collections.abc import Generator
import json
from typing import Any

import requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

TOOLS_INDEX_URL = "https://www.iprwise.com/api/mcp/tools"
REQUEST_TIMEOUT = (10, 60)


class IPRwiseAPIError(Exception):
    """Raised when the IPRwise HTTPS endpoint returns an error or cannot be reached."""


def validate_api_key(api_key: str) -> None:
    key = (api_key or "").strip()
    if not key:
        raise IPRwiseAPIError("IPRwise Personal MCP API Key is missing. Generate a free key at https://www.iprwise.com/ai")
    try:
        resp = requests.get(
            TOOLS_INDEX_URL,
            headers={
                "Authorization": f"Bearer {key}",
                "Accept": "application/json",
                "User-Agent": "iprwise-dify/1.5.0",
            },
            timeout=(10, 20),
        )
    except requests.RequestException as exc:
        raise IPRwiseAPIError(f"Could not connect to www.iprwise.com: {exc}") from exc

    if resp.status_code == 401:
        raise IPRwiseAPIError("Invalid or expired IPRwise API key. Generate a valid iprw_key_... at https://www.iprwise.com/ai")
    if resp.status_code >= 400:
        raise IPRwiseAPIError(f"IPRwise verification returned HTTP {resp.status_code}")


def parse_str_list(raw: Any) -> list[str] | None:
    if raw is None:
        return None
    if isinstance(raw, list):
        items = [str(x).strip() for x in raw if str(x).strip()]
        return items or None
    s = str(raw).strip()
    if not s:
        return None
    if s.startswith("["):
        try:
            parsed = json.loads(s)
            if isinstance(parsed, list):
                items = [str(x).strip() for x in parsed if str(x).strip()]
                return items or None
        except ValueError:
            pass
    # Goods and services wording often contains commas; semicolons then separate the entries.
    separator = ";" if ";" in s else ","
    parts = [p.strip() for chunk in s.splitlines() for p in chunk.split(separator)]
    items = [p for p in parts if p]
    return items or None


# A JSON array of objects, or plain text with one entry per line, stored under main_key.
def parse_object_list(raw: Any, main_key: str) -> list[dict[str, Any]] | None:
    if isinstance(raw, str) and raw.strip().startswith("["):
        try:
            raw = json.loads(raw)
        except ValueError:
            pass
    entries = raw if isinstance(raw, list) else str(raw or "").splitlines()
    items = [e if isinstance(e, dict) else {main_key: str(e).strip()} for e in entries]
    return [i for i in items if i.get(main_key)] or None


def parse_int_list(raw: Any) -> list[int] | None:
    strs = parse_str_list(raw)
    if not strs:
        return None
    out: list[int] = []
    for item in strs:
        out.append(int(float(item)))
    return out or None


def call_iprwise_tool(api_key: str, tool_name: str, payload: dict[str, Any]) -> dict[str, Any]:
    key = (api_key or "").strip()
    if not key:
        raise IPRwiseAPIError("IPRwise API key is missing. Configure iprw_key_... from https://www.iprwise.com/ai")

    clean_body = {k: v for k, v in payload.items() if v is not None and v != ""}
    url = f"{TOOLS_INDEX_URL}/{tool_name}"
    try:
        resp = requests.post(
            url,
            json=clean_body,
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "iprwise-dify/1.5.0",
            },
            timeout=REQUEST_TIMEOUT,
        )
    except requests.RequestException as exc:
        raise IPRwiseAPIError(f"Request to IPRwise failed: {exc}") from exc

    try:
        data: Any = resp.json()
    except ValueError:
        data = {"ok": False, "text": resp.text}

    if not isinstance(data, dict):
        data = {"ok": resp.status_code < 400, "data": data}

    if resp.status_code >= 400 or data.get("ok") is False:
        err_msg = data.get("error_description") or data.get("message") or data.get("text") or data.get("error") or f"HTTP {resp.status_code}"
        raise IPRwiseAPIError(f"IPRwise ({tool_name}) error: {err_msg}")
    return data


def invoke_iprwise(tool: Tool, tool_name: str, payload: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
    api_key = tool.runtime.credentials.get("iprwise_api_key", "")
    try:
        result = call_iprwise_tool(api_key, tool_name, payload)
        text = str(result.get("text") or "").strip()
        if text:
            yield tool.create_text_message(text)
        yield tool.create_json_message(result)
    except IPRwiseAPIError as exc:
        yield tool.create_text_message(str(exc))
