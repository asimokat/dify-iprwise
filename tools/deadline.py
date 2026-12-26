"""Puts the earliest last day of a Madrid refusal above every later one.

WIPO's register does not say whether a refusal is based on an opposition, and that can shorten the period. The lines
built here go above the answer of IPRwise; the answer itself stays as it is. If its wording is not recognised, the
general warning comes first.
"""
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
import re
from typing import Any

from tools.utils import Answer, IPRwiseAPIError

GENERAL_WARNING = (
    "If the refusal is based on a third party's opposition, the period can be shorter; at some offices also if the "
    "holder is resident or established in that country. Read the basis and the period in the refusal notice before "
    "you rely on a date."
)
ESTIMATE = 'A day marked "(estimate)" can be later than the real last day, because the exact start of the period is not known.'
CONFIRM = "Confirm the last day on the official refusal notice; the period printed there prevails."
PASSED = "This day has passed. Check at once whether an extension or another remedy is open."
ENDS_NOW = "This day ends by the clock of the office, not by yours. Check the time there now."
NO_DAY = "No day calculated. Take the last day from the refusal notice."
NO_OFFICE = "Name the refusing office too, for example US. The period depends on it."
BY_OFFICE = "the office refused on its own examination"
BY_OPPOSITION = "the refusal is based on a third party's opposition"
GAZETTE = "the letter arrived on the gazette day"
ON_RECORD = "the refusal in WIPO's register"

DATE = r"(\d{4}-\d{2}-\d{2})"
MARK = r"(?: \((estimate|earliest possible day)[^)]*\))?"
MARKS = ("", "earliest possible day", "estimate")  # the more careful one last
CALCULATOR_DAY = re.compile(rf"^Last day: {DATE}(?: \([A-Z][a-z]+\))?{MARK}", re.M)
PACK_DAY = re.compile(rf"^- (Calculated|Exact|Estimated) last day: {DATE}(.*)$", re.M)
GAZETTE_DAY = re.compile(rf"if notification was made on that day, it is {DATE}")
OPPOSITION = re.compile(rf"If the refusal is based on a third party's opposition, the period is ([^:.\n]+)(?:: last day {DATE}{MARK})?")
SAME_PERIOD = "A refusal based on an opposition has the same period at this office"
HOLDER = re.compile(rf"A holder resident or established in ([^:.\n]+?) has only ([^:.\n]+)(?:: last day {DATE}{MARK})?")
RESIDENT = re.compile("The register shows a holder address there|WIPO records the holder in that country")
OTHER_REFUSALS = re.compile(r"^Other open refusals on this registration[^:\n]*: (.+?)\.(?: Give .*)?$", re.M)
RESPOND_BY = re.compile(rf"\brespond by {DATE}(?! \(estimate)")
CARD_BADGE = re.compile(rf"^By {DATE}( \(earliest\))?$")


def _today() -> tuple[str, str]:
    """Today's date at UTC-12, where a day ends last, and at UTC+14, where it begins first. The office's own clock is
    somewhere between, and the time zone of the server that runs the plugin says nothing about it."""
    oldest, newest = (datetime.now(timezone(timedelta(hours=h))).date().isoformat() for h in (-12, 14))
    return oldest, newest


def clock_note(day: str) -> str:
    oldest, newest = _today()
    if day < oldest:
        return PASSED
    return ENDS_NOW if day <= newest else ""


def check_year(day: str) -> tuple[str, ...]:
    """A start date with the wrong year gives a last day that is a year late."""
    return (f"The date you gave, {day}, is still to come. Check the year.",) if day > _today()[1] else ()


@dataclass(frozen=True)
class Day:
    date: str
    mark: str = ""  # one of MARKS, as IPRwise writes it

    def __str__(self) -> str:
        if not self.mark:
            return self.date
        return f"{self.date} (estimate{', earliest possible day' if self.mark != 'estimate' else ''})"

    @property
    def precision(self) -> str:
        return self.mark or "calculated"


@dataclass(frozen=True)
class Periods:
    """What one answer says about the periods of a refusal. An empty rule means that it says nothing."""

    main: Day | None = None
    gazette: Day | None = None  # later than main, and only right if the letter arrived on the gazette day
    opposition: Day | None = None
    opposition_rule: str = ""
    same: bool = False  # an opposition has the same period
    holder: Day | None = None
    holder_rule: str = ""
    country: str = ""
    resident: bool = False  # WIPO's register shows a holder in that country


def for_resident(periods: Periods) -> Periods:
    """A holder in the country of the office has only the shorter period, so the longer one is dropped."""
    short, main = periods.holder, periods.main
    counted_short = bool(short and main and short.date == main.date)  # else the gazette day belongs to the longer period
    return replace(periods, main=short, gazette=periods.gazette if counted_short else None, holder=None, resident=True)


def read_periods(text: str) -> Periods:
    main = gazette = None
    if found := CALCULATOR_DAY.search(text):
        main = Day(found[1], found[2] or "")
    elif found := PACK_DAY.search(text):
        mark = "estimate" if found[1] == "Estimated" or "estimated" in found[3] else ""
        main = Day(found[2], mark)
        if later := GAZETTE_DAY.search(text):
            main, gazette = Day(found[2], "earliest possible day"), Day(later[1], mark)
    # Days without a mark of their own run from the same start as the main day.
    unmarked = main.mark if main else ""
    opposition, holder = OPPOSITION.search(text), HOLDER.search(text)
    periods = Periods(
        main=main,
        gazette=gazette,
        opposition=Day(opposition[2], opposition[3] or (unmarked if gazette else "")) if opposition and opposition[2] else None,
        opposition_rule=opposition[1] if opposition else "",
        same=SAME_PERIOD in text,
        holder=Day(holder[3], holder[4] or unmarked) if holder and holder[3] else None,
        holder_rule=holder[2] if holder else "",
        country=holder[1] if holder else "",
    )
    return for_resident(periods) if holder and RESIDENT.search(text) else periods


def _undated(periods: Periods, opposed: bool) -> list[str]:
    """Shorter periods that are possible but have no day."""
    lines = []
    rule = periods.opposition_rule
    if not (opposed or periods.same or periods.opposition):
        end = (
            "No day can be calculated from the refusal date; read the answer date in that order at once."
            if " order" in rule
            else "Read the last day in the refusal notice."
        )
        lines.append(f"If {BY_OPPOSITION}, the period is {rule}. {end}" if rule else GENERAL_WARNING)
    if periods.holder_rule and not periods.holder and not (periods.resident and periods.main):
        lines.append(f"A holder resident or established in {periods.country} has only {periods.holder_rule}.")
    return lines


@dataclass(frozen=True)
class Count:
    """A day that one answer gives, with the conditions under which it is the last day."""

    day: Day
    conditions: tuple[str, ...]
    start: str  # what it is counted from, when two answers stand in one list
    on_gazette_day: bool = False


def _counts(periods: Periods, start: str, opposed: bool) -> list[Count]:
    conditions = (BY_OPPOSITION,) if opposed else () if periods.same else (BY_OFFICE,)
    seat = f"the holder is resident or established in {periods.country} ({periods.holder_rule})"
    counts = []
    if periods.opposition and not opposed and not periods.same:
        counts.append(Count(periods.opposition, (f"{BY_OPPOSITION} ({periods.opposition_rule})",), start))
    if periods.resident:
        conditions += (f"{seat}, as WIPO's register shows",)
    elif periods.holder:
        counts.append(Count(periods.holder, (seat,), start))
        conditions += (f"the holder is not resident or established in {periods.country}",)
    if periods.main:
        counts.append(Count(periods.main, conditions, start))
    if periods.gazette:
        counts.append(Count(periods.gazette, conditions, start, on_gazette_day=True))
    return counts


def _merge(counts: list[Count]) -> list[tuple[Day, str, str]]:
    """Day, condition and start of the count, earliest day first. The same day under the same condition is one entry,
    also when both answers give it."""
    groups: dict[tuple[str, tuple[str, ...]], list[Count]] = {}
    for count in counts:
        groups.setdefault((count.day.date, count.conditions), []).append(count)
    entries = []
    for (_, conditions), group in groups.items():
        # A count that does not need the letter to have arrived on the gazette day is enough.
        group = [count for count in group if not count.on_gazette_day] or group
        if group[0].on_gazette_day:
            conditions += (GAZETTE,)
        day = max((count.day for count in group), key=lambda day: MARKS.index(day.mark))
        starts = dict.fromkeys(f"from {count.start}" for count in group if count.start)
        entries.append((day, " and ".join(conditions), f"counted {' and '.join(starts)}" if starts else ""))
    return sorted(entries, key=lambda entry: entry[0].date)


def present(
    answers: list[tuple[Periods, str]],
    *,
    opposed: bool = False,
    basis_given: bool = False,
    warnings: tuple[str, ...] = (),
    no_day: str = NO_DAY,
    notes: tuple[str, ...] = (),
) -> tuple[list[str], dict[str, Any]]:
    """The lines above the answer, earliest day first, and the same facts as output variables.

    answers: the periods of each answer and what they are counted from ("" if there is only one answer).
    A shorter period without a date stands before every date. Then no day counts as the earliest one, unless the user
    has said that the office refused on its own examination.
    """
    dated = any(periods.main for periods, _ in answers)
    undated = [line for periods, _ in answers for line in _undated(periods, opposed)]
    first = list(dict.fromkeys([*warnings, *([] if dated else [no_day]), *undated]))
    days = _merge([count for periods, start in answers for count in _counts(periods, start, opposed)])

    lines = list(first)
    for day, condition, start in days:
        if lines:
            label, joint = "Last day", "only if"
        else:
            label, joint = "Earliest last day" if len(days) > 1 else "Last day", "if"
        parts = [f"{label}: {day}", f"{joint} {condition}" if condition else "", start]
        lines.append(f"{', '.join(part for part in parts if part)}. {clock_note(day.date)}".rstrip())
    if dated and not opposed and all(periods.same for periods, _ in answers):
        lines.append("The period is the same if the refusal is based on an opposition.")
    cautions = [*notes, *([ESTIMATE] if any(day.mark == "estimate" for day, _, _ in days) else []), CONFIRM]

    cases = [
        {"date": day.date, "precision": day.precision, "applies_if": ", ".join(part for part in (condition, start) if part)}
        for day, condition, start in days
    ]
    earliest = cases[0] if dated and (basis_given or not first) else {}
    clock = dict.fromkeys(f"{day.date}: {note}" for day, _, _ in days if (note := clock_note(day.date)))
    fields = {
        "earliest_date": earliest.get("date", ""),
        "earliest_date_precision": earliest.get("precision", ""),
        "earliest_date_applies_if": earliest.get("applies_if", ""),
        "deadline_warning": " ".join([*first, *clock, *cautions]),
        "possible_last_days": cases,
    }
    return lines + cautions, fields


def _line(text: str, label: str) -> str:
    found = re.search(rf"^(?:- )?{re.escape(label)}: (.+)$", text, re.M)
    return found[1].strip() if found else ""


def _above(lines: list[str], text: str) -> str:
    return "\n".join(lines) + (f"\n\n{text}" if text else "")


def ip_deadline_answer(payload: dict[str, Any], text: str, ask_again: Callable[[dict[str, Any]], str]) -> Answer:
    period, _, source = _line(text, "Period at this office").partition(" Source: ")
    calendar = re.search(r"Source: (https?://\S+) \(calendar checked", text)
    facts = {
        "period": period,
        "legal_rule": _line(text, "Legal rule for days on which the office is closed"),
        "period_source_url": source,
        "calendar_source_url": calendar[1] if calendar else "",
    }
    periods = read_periods(text)
    start = payload.get("start_date") or ""
    # The end of a registration and a period of the user's own may well start in the future.
    wrong_year = check_year(start) if payload.get("event") not in ("tm_renewal_6", "custom") else ()
    if payload.get("event") != "madrid_ref_2" and "Type of refusal: " not in text:
        day = periods.main
        clock = clock_note(day.date) if day else ""
        reference = re.search(r"^Reference calculation, .+$", text, re.M)
        fields = {
            "earliest_date": day.date if day else "",
            "earliest_date_precision": day.precision if day else "",
            "earliest_date_applies_if": "",
            "deadline_warning": " ".join(part for part in (*wrong_year, clock, reference[0] if reference else "") if part),
            "possible_last_days": [{"date": day.date, "precision": day.precision, "applies_if": ""}] if day else [],
        }
        lines = [*wrong_year, *([f"Last day: {day}. {clock}"] if clock else [])]
        return Answer(_above(lines, text) if lines else text, {**fields, **facts}, card=False)

    kind = payload.get("start_date_type")
    read_as = f"{start} was read as the WIPO notification date."
    if kind == "office_letter":
        read_as = f"{start} was read as the date on the office's refusal letter."
    elif not kind:
        read_as += " If it is the date printed on the office's refusal letter, set start_date_type to office_letter."
    reason = _line(text, "Note")
    basis = payload.get("refusal_basis")
    lines, fields = present(
        [(periods, "")],
        opposed=basis == "opposition",
        basis_given=bool(basis) and not wrong_year,
        warnings=wrong_year,
        no_day=f"No day calculated. {reason}" if reason else NO_DAY,
        notes=(read_as,) if periods.main and start else (),
    )
    return Answer(_above(lines, text), {**fields, **facts}, card=False)


def refusal_request(payload: dict[str, Any]) -> dict[str, Any]:
    """The first request of madrid_refusal_pack. A typed date never travels with a registration number: it can belong to
    another refusal than the one on record, and a count that mixes the two comes out weeks or months late. The office of
    the refusal on record is not taken for the typed date either: WIPO's register may not show the newest refusal yet."""
    if not (payload.get("irn") and payload.get("notification_date")):
        return payload
    if not payload.get("office"):
        raise ValueError(NO_OFFICE)
    return {k: v for k, v in payload.items() if k != "notification_date"}


def _refusal_days(
    payload: dict[str, Any], text: str, office: str, ask_again: Callable[[dict[str, Any]], str]
) -> tuple[list[str], dict[str, Any]]:
    """The days from the refusal on record and from the typed date, which gets a request of its own, in one list."""
    first = read_periods(text)
    if others := OTHER_REFUSALS.search(text):  # no office was named, so there is no typed date either
        listed = re.sub(r"\((?=\d)", "(refusal of ", others[1])
        warning = (
            f"This answer covers only the refusal by {office}. Other refusals of this registration are open and can have "
            f"an earlier last day: {listed}. Ask again for each office."
        )
        return present([(first, f"the refusal by {office}")], warnings=(warning,))
    typed = payload.get("notification_date") or ""
    wrong_year = check_year(typed)
    notes = (f"{typed} was read as the WIPO notification date of a refusal by {office}.",)
    if not typed or not payload.get("irn"):
        return present([(first, "")], warnings=wrong_year, notes=notes if typed and first.main else ())
    reason = "IPRwise gave no last day for it."
    try:
        second = read_periods(ask_again({"office": office, "notification_date": typed}))
    except IPRwiseAPIError as exc:
        second, reason = Periods(), str(exc)
    if first.resident:
        second = for_resident(second)
    answers = [(p, start) for p, start in ((first, ON_RECORD), (second, f"the date you gave ({typed})")) if p.main]
    if not second.main:
        failure = f"The date you gave ({typed}) could not be counted. {reason}"
        return present(answers or [(first, "")], warnings=(*wrong_year, failure))
    if not first.main:
        notes = (f"IPRwise found no dated refusal by {office} in WIPO's register for this registration. Check the number and the date.", *notes)
    return present(answers, warnings=wrong_year, notes=notes)


def refusal_pack_answer(payload: dict[str, Any], text: str, ask_again: Callable[[dict[str, Any]], str]) -> Answer:
    title = text.split("\n", 1)[0]
    office = re.search(r"· ([A-Z]{2})$", title)
    irn = re.search(r"· IRN (\S+)", title)
    office_code = office[1] if office else str(payload.get("office") or "").upper()
    lines, fields = _refusal_days(payload, text, office_code, ask_again)
    mark = re.search(r"^Trademark: (.+?)(?: \(classes [^)]*\))?$", text, re.M)
    goods = re.search(r"^2\. .+\n((?:.+\n)*)", text, re.M)
    fields |= {
        "office": office_code,
        "irn": irn[1] if irn else "",
        "mark": mark[1] if mark else "",
        "office_rule": _line(text, "Office rule"),
        "legal_rule": _line(text, "Legal rule"),
        "goods_check": [line[2:] for line in goods[1].splitlines() if line.startswith('- "')] if goods else [],
        "local_agent_rule": _line(text, "Local agent rule"),
        "power_of_attorney": _line(text, "Power of attorney"),
        "refusal_notice_url": _line(text, "Official WIPO refusal PDF"),
        "madrid_monitor_url": _line(text, "WIPO Madrid Monitor"),
        "refusal_reader_url": _line(text, "Refusal Solution Desk"),
        "attorney_directory_url": _line(text, "Local IP attorney directory"),
        "quote_request_url": _line(text, "Request local counsel quotes"),
    }
    return Answer(_above(lines, text), fields, card=False)


def mark_estimates(text: str) -> str:
    """The register gives a response day without saying that it is an estimate."""
    text = CARD_BADGE.sub(lambda m: f"By {Day(m[1], 'earliest possible day' if m[2] else 'estimate')}", text)
    return RESPOND_BY.sub(r"respond by \1 (estimate)", text)


def register_answer(payload: dict[str, Any], text: str, ask_again: Callable[[dict[str, Any]], str]) -> Answer:
    still_open = any("respond by " in line and " · closed" not in line for line in text.splitlines())
    marked = mark_estimates(text)
    return Answer(_above([GENERAL_WARNING], marked) if still_open else marked, rewrite=mark_estimates)
