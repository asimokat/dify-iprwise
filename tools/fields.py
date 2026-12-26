"""Reads the fee and Nice answers into output variables. A line that is missing leaves its variable empty."""
from collections.abc import Callable
import re
from typing import Any

from tools.utils import Answer

FEE_LINE = re.compile(r"^- (.+?): (.+)\. Tariff in force since (\S+)\. Source: (\S+)$", re.M)
FEE_OPTION = re.compile(r"([\d,]+(?:\.\d+)?) ([A-Z]{3}) \((.*?)\)(?=; [\d,.]+ [A-Z]{3} \(|$)")
MADRID_FEE = re.compile(r"^- (.+?): (?:(individual|complementary) fee )?([\d,]+(?:\.\d+)?)(?: \((?:since (\S+)|[^)]*)\))?$", re.M)
MADRID_TOTAL = re.compile(r"^- Total payable to WIPO: ([\d,]+(?:\.\d+)?) CHF", re.M)
NICE_LINE = re.compile(r'^- "(.*?)": (.+)$', re.M)
# The heaviest change first: one term can match several entries.
NICE_STATUS = (
    ("DELETED", "deleted"),
    ("REWORDED", "reworded"),
    ("NEW WORDING", "new wording"),
    ("NEW ENTRY", "new"),
    ("still valid; the entry was updated", "entry updated"),
    ("unchanged", "unchanged"),
    ("not in the Nice", "not found"),
)


def _amount(text: str) -> int | float:
    number = float(text.replace(",", ""))
    return int(number) if number.is_integer() else number


def _find(pattern: str, text: str) -> str:
    found = re.search(pattern, text, re.M)
    return found[1] if found else ""


def official_fees_answer(payload: dict[str, Any], text: str, ask_again: Callable[[dict[str, Any]], str]) -> Answer:
    national, _, madrid = text.partition("\nMadrid route ")
    fees = [
        {"office": office, "amount": _amount(amount), "currency": currency, "option": option, "tariff_since": since, "source_url": url}
        for office, options, since, url in FEE_LINE.findall(national)
        for amount, currency, option in FEE_OPTION.findall(options)
    ]
    fields: dict[str, Any] = {
        "fees": fees,
        "madrid_fees_chf": [
            {"item": item, "kind": kind or "", "amount": _amount(amount), "since": since or ""}
            for item, kind, amount, since in MADRID_FEE.findall(madrid)
        ],
        "table_checked_on": _find(r"table checked (\d{4}-\d{2}-\d{2})", text),
        "fee_estimator_url": _find(r"^Fee estimator: (\S+)", text),
    }
    total = MADRID_TOTAL.search(madrid)
    if total:
        fields["madrid_total_chf"] = _amount(total[1])
    return Answer(text, fields)


def nice_2027_answer(payload: dict[str, Any], text: str, ask_again: Callable[[dict[str, Any]], str]) -> Answer:
    results = [
        {"term": term, "status": next((name for start, name in NICE_STATUS if start in detail), ""), "detail": detail}
        for term, detail in NICE_LINE.findall(text)
    ]
    return Answer(text, {
        "summary": _find(r"^(\d+ term\(s\): .+)$", text),
        "results": results,
        "changed_terms": [r["term"] for r in results if r["status"] not in ("unchanged", "not found", "")],
        "not_found_terms": [r["term"] for r in results if r["status"] == "not found"],
        "nice_2027_url": _find(r"(https://\S+/nice-classification-2027)$", text),
    })
