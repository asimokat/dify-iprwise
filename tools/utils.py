from collections.abc import Callable, Generator
from dataclasses import dataclass, field
import json
import re
from typing import Any

import requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

TOOLS_URL = "https://www.iprwise.com/api/mcp/tools"
USER_AGENT = "iprwise-dify/1.6.0"
# Two calls in a row must stay under the 120 seconds that main.py allows.
CALL_TIMEOUT = (10, 60)
CHECK_TIMEOUT = (10, 30)

BAD_KEY = "The IPRwise API key is missing, wrong, expired or revoked. Create a key (iprw_key_...) at https://www.iprwise.com/ai"
DAILY_LIMIT = "Daily limit reached. It resets at 00:00 UTC."


class IPRwiseAPIError(Exception):
    """The call got no usable answer. The message is written for the user."""


class IPRwiseDailyLimitError(IPRwiseAPIError):
    """The account has used its calls for today."""


@dataclass
class Answer:
    """What the user gets. rewrite goes over every text of the JSON.

    With card=False the JSON carries the output fields instead of the display card of IPRwise. That card shows a last
    day without its condition, and Dify does not display it.
    """

    text: str
    fields: dict[str, Any] = field(default_factory=dict)
    rewrite: Callable[[str], str] | None = None
    card: bool = True


def _headers(api_key: str) -> dict[str, str]:
    key = (api_key or "").strip()
    if not key:
        raise IPRwiseAPIError(BAD_KEY)
    return {"Authorization": f"Bearer {key}", "Accept": "application/json", "User-Agent": USER_AGENT}


def _read(response: requests.Response) -> dict[str, Any]:
    status = response.status_code
    if status == 401:
        raise IPRwiseAPIError(BAD_KEY)
    try:
        data = response.json()
    except ValueError:
        data = None
    if not isinstance(data, dict):
        raise IPRwiseAPIError(f"IPRwise sent an answer that cannot be read (HTTP {status}). Try again later.")
    if status < 400 and data.get("ok") is True:  # IPRwise sends ok: true with every answer that counts
        return data
    reason = next((data[k] for k in ("error_description", "message", "error") if isinstance(data.get(k), str)), "")
    if reason.startswith("Daily limit reached"):
        raise IPRwiseDailyLimitError(DAILY_LIMIT)
    if status < 500 and " " in reason:  # a sentence for the user, not a code such as unknown_tool
        raise IPRwiseAPIError(reason)
    raise IPRwiseAPIError(f"IPRwise could not answer this call (HTTP {status}). Try again later.")


def _unreachable(exc: requests.RequestException) -> IPRwiseAPIError:
    return IPRwiseAPIError(f"Could not reach www.iprwise.com ({type(exc).__name__}). Try again later.")


def validate_api_key(api_key: str) -> None:
    headers = _headers(api_key)
    try:
        response = requests.get(TOOLS_URL, headers=headers, timeout=(10, 20))
    except requests.RequestException as exc:
        raise _unreachable(exc) from exc
    _read(response)


def call_iprwise_tool(
    api_key: str, tool_name: str, body: dict[str, Any], timeout: tuple[int, int] = CALL_TIMEOUT
) -> dict[str, Any]:
    headers = _headers(api_key)
    try:
        response = requests.post(f"{TOOLS_URL}/{tool_name}", json=body, headers=headers, timeout=timeout)
    except requests.RequestException as exc:
        raise _unreachable(exc) from exc
    result = _read(response)
    if not _answer_text(result):
        raise IPRwiseAPIError("IPRwise sent an empty answer. Try again later.")
    return result


def _split(raw: Any, separators: str) -> list[str] | None:
    """A list, a JSON array, or text cut at new lines and at the given characters."""
    if isinstance(raw, str) and raw.strip().startswith("["):
        try:
            raw = json.loads(raw)
        except ValueError:
            pass
    parts = raw if isinstance(raw, list) else re.split(f"[{separators}\n]", "" if raw is None else str(raw))
    return [text for part in parts if (text := str(part).strip())] or None


def parse_terms(raw: Any) -> list[str] | None:
    """Goods and services. A comma is part of the wording ("computer software, recorded")."""
    return _split(raw, ";；")


def parse_str_list(raw: Any) -> list[str] | None:
    """Codes and names. Commas separate them, unless the text uses semicolons."""
    return _split(raw, ";；" if re.search("[;；]", str(raw)) else ",，、")


def parse_int_list(raw: Any, name: str) -> list[int] | None:
    return [parse_int(item, name) for item in parse_str_list(raw) or []] or None


def parse_object_list(raw: Any, main_key: str) -> list[dict[str, Any]] | None:
    """A JSON array of objects, or one entry per line, which then becomes main_key."""
    if isinstance(raw, str) and raw.strip().startswith("["):
        try:
            raw = json.loads(raw)
        except ValueError:
            pass
    entries = raw if isinstance(raw, list) else str(raw or "").splitlines()
    items = [e if isinstance(e, dict) else {main_key: str(e).strip()} for e in entries]
    return [i for i in items if i.get(main_key)] or None


def parse_number(raw: Any, name: str) -> float | None:
    if raw is None or str(raw).strip() == "":
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        raise ValueError(f"{name}: enter a number.") from None


def parse_int(raw: Any, name: str) -> int | None:
    number = parse_number(raw, name)
    if number is None:
        return None
    if not number.is_integer():
        raise ValueError(f"{name}: enter a whole number.")
    return int(number)


def parse_bool(raw: Any, name: str) -> bool | None:
    """Text needs its own reading: bool("false") is True in Python."""
    word = "" if raw is None else str(raw).strip().lower()
    if word == "":
        return None
    if word in ("true", "yes", "y", "1", "1.0"):
        return True
    if word in ("false", "no", "n", "0", "0.0"):
        return False
    raise ValueError(f"{name}: use true or false.")


COMMA_TERM = re.compile(r'"([^"\n]*,[^"\n]*)"(?::| →) (?:not in the Nice alphabetical list|not in MGS as written|notFound)')


def comma_hint(text: str) -> str:
    """A list separated by commas arrives as one long term. Say so when that term is not found."""
    found = COMMA_TERM.search(text)
    return f'"{found[1]}" was checked as one term. Separate terms with semicolons; a comma stays inside a term.' if found else ""


def _answer_text(result: dict[str, Any]) -> str:
    text = result.get("text")
    if not text:
        parts = result.get("content")
        text = "\n".join(str(p.get("text") or "") for p in parts if isinstance(p, dict)) if isinstance(parts, list) else ""
    return str(text).strip()


def _map_strings(value: Any, change: Callable[[str], str]) -> Any:
    if isinstance(value, str):
        return change(value)
    if isinstance(value, list):
        return [_map_strings(item, change) for item in value]
    if isinstance(value, dict):
        return {key: _map_strings(item, change) for key, item in value.items()}
    return value


def _answer_json(result: dict[str, Any], original: str, shown: str, answer: Answer) -> dict[str, Any]:
    """The JSON of IPRwise with the shown text in place of every copy of the original one."""

    def change(text: str) -> str:
        bare = text.strip()
        if bare and (bare == original or "\n" in bare and original.startswith(bare)):
            return shown
        return answer.rewrite(text) if answer.rewrite else text

    data = _map_strings(result, change)
    if answer.card:
        return data
    data.pop("structuredContent", None)
    return {**answer.fields, **data}


Shape = Callable[[dict[str, Any], str, Callable[[dict[str, Any]], str]], Answer]


def invoke_iprwise(
    tool: Tool,
    tool_name: str,
    inputs: dict[str, Any],
    shape: Shape | None = None,
    first_request: Callable[[dict[str, Any]], dict[str, Any]] | None = None,
) -> Generator[ToolInvokeMessage, None, None]:
    """One call: text, one variable per output field, JSON.

    An error is raised, not returned as text, so that a workflow can retry or take its error branch.
    """
    api_key = tool.runtime.credentials.get("iprwise_api_key", "")
    inputs = {k: v.strip() if isinstance(v, str) else v for k, v in inputs.items()}
    inputs = {k: v for k, v in inputs.items() if v is not None and v != ""}

    def ask_again(body: dict[str, Any]) -> str:
        return _answer_text(call_iprwise_tool(api_key, tool_name, body, CHECK_TIMEOUT))

    result = call_iprwise_tool(api_key, tool_name, first_request(inputs) if first_request else inputs)
    original = _answer_text(result)
    answer = shape(inputs, original, ask_again) if shape else Answer(original)
    shown = "\n\n".join(part for part in (answer.text, comma_hint(original)) if part)
    if shown:
        yield tool.create_text_message(shown)
    for name, value in answer.fields.items():
        yield tool.create_variable_message(name, value)
    yield tool.create_json_message(_answer_json(result, original, shown, answer))
