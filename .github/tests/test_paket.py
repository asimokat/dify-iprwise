"""Checks the package without Dify and without network: python -B -m unittest discover -s .github/tests -v

dify_plugin and requests are replaced by small stand-ins. The answers below have the form of real IPRwise answers with
invented data. The server versions word the pack differently, so the tests use each wording.
"""
from datetime import datetime, timezone
import importlib
import json
from pathlib import Path
import re
import sys
import types
import unittest
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


class RequestError(Exception):
    pass


class FakeTool:
    def __init__(self, key="iprw_key_test"):
        self.runtime = types.SimpleNamespace(credentials={"iprwise_api_key": key})

    def create_text_message(self, text):
        return ("text", text)

    def create_json_message(self, data):
        return ("json", data)

    def create_variable_message(self, name, value):
        return ("variable", name, value)


def install_stand_ins():
    def module(name, **members):
        sys.modules[name] = types.ModuleType(name)
        vars(sys.modules[name]).update(members)

    module("requests", post=None, get=None, Response=object, RequestException=RequestError)
    module("dify_plugin", Tool=FakeTool, ToolProvider=object, Plugin=mock.Mock(), DifyPluginEnv=mock.Mock())
    module("dify_plugin.entities")
    module("dify_plugin.entities.tool", ToolInvokeMessage=object)
    module("dify_plugin.errors")
    module("dify_plugin.errors.tool", ToolProviderCredentialValidationError=type("CredentialError", (Exception,), {}))


install_stand_ins()
utils = importlib.import_module("tools.utils")
deadline = importlib.import_module("tools.deadline")

TOOL_FILES = sorted((ROOT / "tools").glob("*.yaml"))
TOOLS = {path.stem: yaml.safe_load(path.read_text(encoding="utf-8")) for path in TOOL_FILES}
TEXT_FILES = [p for p in ROOT.rglob("*") if p.suffix in (".yaml", ".md", ".toml") and ".git" not in p.relative_to(ROOT).parts]


class Reply:
    def __init__(self, status, body):
        self.status_code, self.body = status, body

    def json(self):
        if isinstance(self.body, str):
            raise ValueError("not JSON")
        return self.body


def run(name, parameters, *replies):
    """Runs one tool against the given answers. Returns its text, its variables, its JSON and the sent bodies."""
    module = importlib.import_module(f"tools.{name}")
    tool = getattr(module, "".join(part.capitalize() for part in name.split("_")) + "Tool")()
    answers = [r if isinstance(r, (Reply, Exception)) else Reply(200, {"ok": True, "tool": name, "text": r}) for r in replies]
    with mock.patch.object(utils.requests, "post", side_effect=answers) as post:
        messages = list(tool._invoke(parameters))
    text = "".join(m[1] for m in messages if m[0] == "text")
    variables = {m[1]: m[2] for m in messages if m[0] == "variable"}
    data = next(m[1] for m in messages if m[0] == "json")
    return text, variables, data, [call.kwargs["json"] for call in post.call_args_list]


CALCULATOR = """CIPO \u2014 Canada: Madrid Provisional Refusal: Response Deadline
Type of refusal: raised in the office's own examination (ex officio).
Period at this office: 6 months from the date of the office's refusal. Source: https://www.wipo.int/time-limits
Start date 2099-12-01; the office's letter is assumed to be dated 2099-11-27. 2099-11-27 + 6 months = 2100-05-27 (Thursday).
Last day: 2100-05-27 (Thursday) (estimate). The office is open that day, so the date does not move.
Note: Estimated day: the period runs from the date on the office's letter, which was not given.
Note: If the refusal is based on a third party's opposition, the period is 2 months from the date of the office's refusal: last day 2100-01-27 (estimate).
Note: The period printed in the refusal letter itself prevails.
Legal rule for days on which the office is closed: Trademarks Act s. 66(1)."""
ORDER_NOTE = "Note: If the refusal is based on a third party's opposition, the period is 40 days from the date of the TTAB order setting the trial schedule: read the answer date in that order at once."
OPPOSITION_NOTE = CALCULATOR.splitlines()[6]


def pack(day, *notes, title="IRN 1234567 · CA"):
    """An answer of madrid_refusal_pack. day="" is the answer when no refusal is on record."""
    counted = f"{day} [estimated from available date]" if day else "provide notification_date (YYYY-MM-DD) to compute the exact rollover date."
    lines = f"""WIPO Madrid Provisional Refusal 3-in-1 Solution Pack · {title}
Trademark: MAVIKORU (classes 20)

1. Deadline & Official Fees
- Office rule: 6 month(s) from Office refusal letter date (estimated from REGEDAT minus 1 business day)
- Calculated last day: {counted}
@NOTES@
- Legal rule: Trademarks Act s. 66(1)

2. Goods & Services Check (Nice NCL 13-2027 & WIPO MGS)
- "umbrellas": unchanged (class 18, 180043)
- "shoes, boots": notFound

3. Local Counsel & Action Links
- Official WIPO refusal PDF: https://madrid.wipo.int/sample
- Local IP attorney directory: https://www.iprwise.com/professionals?country=CA"""
    return lines.replace("@NOTES@\n", "".join(f"{note}\n" for note in notes))


def opposed(day):
    return f"- If the refusal is based on a third party's opposition, the period is 2 months from the date of the office's refusal: last day {day} (estimated from available date)."


def seat(day, end=""):
    return f"A holder resident or established in Germany has only 2 months: last day {day}.{end}"


OPPOSED_IN_OTHER_WORDS = "- Check first, type of refusal not confirmed: If the refusal is based on a third party's opposition, the period is 2 months from the date of the office's refusal: last day 2100-01-27 (estimate). The last day calculated below applies only if the office refused on its own examination. Source: https://www.wipo.int/time-limits"
SAME_PERIOD_NOTE = "- Opposition-based refusal: A refusal based on an opposition has the same period at this office. Source: https://www.wipo.int/time-limits"
GAZETTE_NOTE = "- Notification date not confirmed: WIPO's register shows the gazette day (2099-12-15) instead, and the refusal may have been notified earlier. The date above is the earliest possible last day; if notification was made on that day, it is {}. Unless the actual day is confirmed, work to the earlier date."
FEES = """Official trademark filing fees for 2 classes (government fees only, attorney fees not included; table checked 2026-11-16).

National filing at each office:
- United States (USPTO): 700 USD (Base application (ID Manual terms)); 1,100 USD (Free-form description (+$200 per class)). Tariff in force since 2025-01-18. Source: https://www.uspto.gov/fees
- Canada (CIPO): 640.27 CAD (Online filing). Tariff in force since 2026-01-01. Source: https://ised-isde.canada.ca/fees

Madrid route (one international application through WIPO, fees in CHF):
- Basic fee: 653 (black and white mark)
- United States (USPTO): individual fee 920 (since 2026-04-12)
- Total payable to WIPO: 1,573 CHF. The office of origin may charge its own handling fee on top.

Fee estimator: https://www.iprwise.com/fee-estimator"""
NICE = """Nice Classification NCL(13-2027) check
3 term(s): 1 deleted, 1 unchanged, 1 not found.

- "umbrellas": unchanged (class 18, basic no. 180043)
- "sample goods": DELETED in the 2027 version (class 9, basic no. 090000; no direct equivalent in the 2027 list)
- "shoes, boots": not in the Nice alphabetical list or class headings (check the exact wording)

All changes by class: https://www.iprwise.com/nice-classification-2027"""


class Package(unittest.TestCase):
    def test_provider_lists_every_tool(self):
        provider = yaml.safe_load((ROOT / "provider" / "iprwise.yaml").read_text(encoding="utf-8"))
        self.assertEqual(sorted(provider["tools"]), [f"tools/{path.name}" for path in TOOL_FILES])
        self.assertEqual(len(TOOL_FILES), 36)

    def test_sources_exist_and_compile(self):
        for name, tool in TOOLS.items():
            self.assertEqual(tool["extra"]["python"]["source"], f"tools/{name}.py")
            self.assertTrue((ROOT / "tools" / f"{name}.py").is_file(), name)
        for path in ROOT.rglob("*.py"):
            compile(path.read_text(encoding="utf-8"), str(path), "exec")

    def test_files_that_the_packaging_tool_does_not_ask_for(self):
        """The official tool packs a plugin without some of these. Dify or the marketplace then fails later."""
        manifest = yaml.safe_load((ROOT / "manifest.yaml").read_text(encoding="utf-8"))
        provider = yaml.safe_load((ROOT / manifest["plugins"]["tools"][0]).read_text(encoding="utf-8"))
        for key in ("author", "name", "type", "created_at", "privacy", "repo", "contact"):
            self.assertTrue(manifest.get(key), key)
        self.assertRegex(manifest["meta"]["minimum_dify_version"], r"^\d+\.\d+\.\d+$")
        self.assertEqual(provider["identity"]["name"], manifest["name"])
        entry = manifest["meta"]["runner"]["entrypoint"] + ".py"
        for name in (entry, provider["extra"]["python"]["source"], manifest["privacy"], "README.md", "LICENSE", "requirements.txt"):
            self.assertTrue((ROOT / name).is_file() and (ROOT / name).stat().st_size, name)
        for path in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\((?!https?:)([^)#]+)\)", path.read_text(encoding="utf-8")):
                self.assertTrue((path.parent / link).is_file(), f"{path.name}: {link}")

    def test_tool_files_and_their_code_agree(self):
        for name, tool in TOOLS.items():
            self.assertEqual(tool["identity"]["name"], name)
            read = re.findall(r'tool_parameters\.get\("(\w+)"\)', (ROOT / "tools" / f"{name}.py").read_text(encoding="utf-8"))
            self.assertEqual(sorted(read), sorted(p["name"] for p in tool.get("parameters", [])), name)
            for p in tool.get("parameters", []):
                self.assertIn(p["type"], ("string", "number", "boolean", "select"), f"{name}.{p['name']}")
                self.assertEqual(p["type"] == "select", bool(p.get("options")), f"{name}.{p['name']}")

    def test_one_version(self):
        version = yaml.safe_load((ROOT / "manifest.yaml").read_text(encoding="utf-8"))["version"]
        self.assertIn(f'\nversion = "{version}"\n', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertEqual(utils.USER_AGENT, f"iprwise-dify/{version}")

    def test_text_rules(self):
        for path in TEXT_FILES:
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"\b([A-Za-z]{2,}) +\1\b", text, re.I), f"{path.name}: doubled word")
            self.assertNotIn("\u2014", text, f"{path.name}: em dash")

    def test_no_word_of_the_marketplace_money_scan(self):
        # The marketplace reads each of these words as a money movement and sends the package to a manual review.
        flagged = re.compile(r"\b(payments?|checkout|charge[sd]?|refund(s|ed)?|payouts?|transactions?|trading|withdraw(al|s)?|deposits?)\b", re.I)
        for path in (*TEXT_FILES, *ROOT.glob("tools/*.py"), *ROOT.glob("provider/*.py")):
            self.assertIsNone(flagged.search(path.read_text(encoding="utf-8")), path.name)

    def test_people_see_three_languages(self):
        shown = [(f"{n}.{p['name']}", p[k]) for n, t in TOOLS.items() for p in t["parameters"] for k in ("label", "human_description")]
        shown += [(n, block) for n, t in TOOLS.items() for block in (t["identity"]["label"], t["description"]["human"])]
        shown += [(f"{n}.{p['name']}={o['value']}", o["label"]) for n, t in TOOLS.items() for p in t["parameters"] for o in p.get("options", [])]
        for name, block in shown:
            self.assertEqual(set(block), {"en_US", "zh_Hans", "ja_JP"}, name)
            self.assertTrue(all(value.strip() and len(value) < 1024 for value in block.values()), name)

    def test_icon_and_dify_version(self):
        manifest = yaml.safe_load((ROOT / "manifest.yaml").read_text(encoding="utf-8"))
        self.assertTrue((ROOT / "_assets" / manifest["icon"]).is_file())
        if "icon_dark" in manifest:  # Dify reads this field since 1.6.0
            self.assertTrue((ROOT / "_assets" / manifest["icon_dark"]).is_file())
            self.assertGreaterEqual(tuple(map(int, manifest["meta"]["minimum_dify_version"].split("."))), (1, 6, 0))


    def test_repository_files_stay_out_of_the_package(self):
        ignored = set((ROOT / ".difyignore").read_text(encoding="utf-8").split())
        # ".git" without a slash also matches the file of a git worktree.
        for pattern in (".difyignore", ".git", ".github/", "tests/", "__pycache__/", ".venv/", ".env*", "*.log", ".idea/", ".vscode/", ".DS_Store", "Thumbs.db"):
            self.assertIn(pattern, ignored)


class Inputs(unittest.TestCase):
    def test_lists(self):
        self.assertEqual(utils.parse_str_list("a; b, c"), ["a", "b, c"])
        self.assertEqual(utils.parse_str_list("US, EM\nJP"), ["US", "EM", "JP"])
        self.assertEqual(utils.parse_int_list("9, 25", "classes"), [9, 25])
        self.assertIsNone(utils.parse_str_list(" "))

    def test_comma_stays_inside_a_term(self):
        self.assertEqual(utils.parse_terms("computer software, recorded; umbrellas\neyeglasses"), ["computer software, recorded", "umbrellas", "eyeglasses"])
        self.assertEqual(utils.parse_terms('["shoes, boots"]'), ["shoes, boots"])
        for name, key in (("nice_2027_check", "terms"), ("madrid_goods_services", "terms"), ("madrid_refusal_pack", "refused_terms")):
            sent = run(name, {key: "computer software, recorded; umbrellas"}, "Sample answer")[3]
            self.assertEqual(sent[0][key], ["computer software, recorded", "umbrellas"], name)

    def test_objects(self):
        self.assertEqual(utils.parse_object_list('[{"document_number": "US 1", "type": "us_patent"}]', "document_number"), [{"document_number": "US 1", "type": "us_patent"}])
        self.assertEqual(utils.parse_object_list("US 1\n\n[1] Smith, A paper, 2020", "document_number"), [{"document_number": "US 1"}, {"document_number": "[1] Smith, A paper, 2020"}])

    def test_numbers_and_booleans(self):
        self.assertIs(utils.parse_bool("false", "madrid"), False)
        self.assertIs(utils.parse_bool("True", "madrid"), True)
        self.assertIs(utils.parse_bool(False, "madrid"), False)
        self.assertIsNone(utils.parse_bool("", "madrid"))
        self.assertEqual(utils.parse_int("10", "limit"), 10)
        for call in (lambda: utils.parse_bool("maybe", "madrid"), lambda: utils.parse_int(2.5, "limit"), lambda: utils.parse_int("ten", "limit")):
            self.assertRaises(ValueError, call)
        self.assertEqual(run("official_fees", {"offices": "US", "madrid": "false"}, FEES)[3], [{"offices": ["US"], "madrid": False}])


class Answers(unittest.TestCase):
    def test_text_and_json(self):
        text, variables, data, sent = run("madrid_top_representatives", {"country": "TR", "limit": 5.0}, "Sample answer")
        self.assertEqual((text, variables, sent), ("Sample answer", {}, [{"country": "TR", "limit": 5}]))
        self.assertEqual(data["text"], "Sample answer")

    def test_errors_are_raised(self):
        cases = [
            (Reply(400, {"ok": False, "tool": "madrid_mark", "error": "Give an irn or a query"}), "^Give an irn or a query$"),
            (Reply(401, {"error": "invalid_token"}), "API key"),
            (Reply(429, {"ok": False, "error": "Daily limit reached for this IPRwise account (300 tool calls a day)."}), r"^Daily limit reached\. It resets at 00:00 UTC\.$"),
            (Reply(404, {"ok": False, "error": "unknown_tool"}), "HTTP 404"),
            (Reply(503, {"error": "temporarily_unavailable"}), "HTTP 503"),
            (Reply(502, "<html>secret page</html>"), "^((?!secret).)*HTTP 502((?!secret).)*$"),
        ]
        for reply, message in cases:
            with self.subTest(status=reply.status_code), self.assertRaisesRegex(utils.IPRwiseAPIError, message):
                run("madrid_mark", {"irn": "1"}, reply)

    def test_only_ok_true_with_a_text_is_an_answer(self):
        """HTTP 200 alone proves nothing: a proxy, a login page or a half answer can carry it too."""
        text = {"text": "Last day: 2100-05-27 (Thursday)."}
        bodies = ["", "<html>", '{"ok": true, "text": ', None, [], [text], {}, text, {"ok": False, **text}, {"ok": "true", **text}, {"ok": 1, **text}]
        bodies += [{"ok": True}, {"ok": True, "text": " \n"}, {"ok": True, "text": None, "content": []}, {"ok": True, "structuredContent": {"headlineValue": "2100-05-27"}}]
        for body in bodies:
            for name in ("madrid_mark", "ip_deadline", "madrid_refusal_pack", "official_fees", "nice_2027_check"):
                with self.subTest(tool=name, body=body), self.assertRaisesRegex(utils.IPRwiseAPIError, r"^IPRwise .* Try again later\.$"):
                    run(name, {}, Reply(200, body))

    def test_key_check_needs_ok_true(self):
        with mock.patch.object(utils.requests, "get", return_value=Reply(200, {"ok": True, "count": 36})):
            utils.validate_api_key("iprw_key_test")
        for body in ("", {}, {"count": 36}, {"ok": False}):
            with self.subTest(body=body), mock.patch.object(utils.requests, "get", return_value=Reply(200, body)):
                self.assertRaises(utils.IPRwiseAPIError, utils.validate_api_key, "iprw_key_test")

    def test_comma_hint(self):
        self.assertTrue(run("nice_2027_check", {"terms": "shoes, boots"}, NICE)[0].endswith("Separate terms with semicolons; a comma stays inside a term."))
        self.assertNotIn("semicolons", run("nice_2027_check", {"terms": "umbrellas"}, NICE.replace("shoes, boots", "shoes"))[0])

    def test_variables_match_the_schema(self):
        samples = {"ip_deadline": CALCULATOR, "madrid_refusal_pack": pack("2100-05-27", opposed("2100-01-27")), "official_fees": FEES, "nice_2027_check": NICE}
        self.assertEqual(sorted(samples), sorted(n for n, t in TOOLS.items() if "output_schema" in t))
        kinds = {"string": str, "array": list, "number": (int, float)}
        for name, sample in samples.items():
            schema = TOOLS[name]["output_schema"]["properties"]
            for text in (sample, "An answer in an unknown form, 2100-01-01."):
                variables = run(name, {"event": "madrid_ref_2"} if name == "ip_deadline" else {}, text)[1]
                self.assertLessEqual(set(schema) - set(variables), {"madrid_total_chf"}, name)
                self.assertEqual(set(variables) - set(schema), set(), name)
                for key, value in variables.items():
                    self.assertIsInstance(value, kinds[schema[key]["type"]], f"{name}.{key}")

    def test_fees_and_nice_results(self):
        fees = run("official_fees", {"offices": "US, CA", "madrid": True}, FEES)[1]
        self.assertEqual([(f["office"], f["amount"], f["currency"]) for f in fees["fees"]], [("United States (USPTO)", 700, "USD"), ("United States (USPTO)", 1100, "USD"), ("Canada (CIPO)", 640.27, "CAD")])
        self.assertEqual((fees["madrid_total_chf"], [f["amount"] for f in fees["madrid_fees_chf"]]), (1573, [653, 920]))
        nice = run("nice_2027_check", {"terms": "umbrellas"}, NICE)[1]
        self.assertEqual([r["status"] for r in nice["results"]], ["unchanged", "deleted", "not found"])
        self.assertEqual((nice["changed_terms"], nice["not_found_terms"]), (["sample goods"], ["shoes, boots"]))


class Clock(datetime):
    """The time of the tests: after the start dates and before the last days of the samples."""
    moment = datetime(2100, 1, 20, 12, tzinfo=timezone.utc)

    @classmethod
    def now(cls, tz=None):
        return cls.moment.astimezone(tz)


class Deadlines(unittest.TestCase):
    """The earliest day comes first, each later day only with its condition, an undated shorter period before any day."""

    def setUp(self):
        self.enterContext(mock.patch.object(deadline, "datetime", Clock))

    def ask(self, text, **parameters):
        return run("ip_deadline", {"event": "madrid_ref_2", "office": "CIPO", "start_date": "2099-12-01", **parameters}, text)

    def days(self, variables):
        return [day["date"] for day in variables["possible_last_days"]]

    def test_earlier_opposition_day_comes_first(self):
        text, variables, _, _ = self.ask(CALCULATOR)
        first, second = text.splitlines()[:2]
        self.assertTrue(first.startswith("Earliest last day: 2100-01-27 (estimate), if the refusal is based on a third party's opposition"), first)
        self.assertEqual(second, "Last day: 2100-05-27 (estimate), only if the office refused on its own examination.")
        self.assertIn(deadline.ESTIMATE, text)
        self.assertTrue(text.endswith("\n" + deadline.CONFIRM + "\n\n" + CALCULATOR))
        self.assertEqual(next(iter(variables)), "earliest_date")
        self.assertEqual((variables["earliest_date"], variables["earliest_date_precision"]), ("2100-01-27", "estimate"))
        self.assertEqual(self.days(variables), ["2100-01-27", "2100-05-27"])
        self.assertTrue(all(day["applies_if"] for day in variables["possible_last_days"]))

    def test_order_comes_before_the_day(self):
        sample = CALCULATOR.replace(OPPOSITION_NOTE, ORDER_NOTE)
        text, variables, _, _ = self.ask(sample)
        self.assertRegex(text.splitlines()[0], "^If the refusal is based on a third party's opposition, the period is 40 days .* No day can be calculated")
        self.assertEqual((variables["earliest_date"], self.days(variables)), ("", ["2100-05-27"]))
        self.assertTrue(variables["deadline_warning"].startswith("If the refusal is based on"))
        self.assertEqual(self.ask(sample, refusal_basis="ex_officio")[1]["earliest_date"], "2100-05-27")

    def test_no_opposition_information(self):
        for sample in (CALCULATOR.replace(OPPOSITION_NOTE + "\n", ""), "Your last day is 2100-05-27."):
            text, variables, _, _ = self.ask(sample)
            self.assertIn(deadline.GENERAL_WARNING, text.splitlines()[:2])
            self.assertEqual(variables["earliest_date"], "")

    def test_local_holder_and_same_period(self):
        sample = CALCULATOR.replace(OPPOSITION_NOTE, "Note: A holder resident or established in Germany has only 2 months: last day 2100-02-01.\nNote: A refusal based on an opposition has the same period at this office.")
        text, variables, _, _ = self.ask(sample)
        self.assertTrue(text.startswith("Earliest last day: 2100-02-01 (estimate), if the holder is resident or established in Germany (2 months).\nLast day: 2100-05-27 (estimate), only if the holder is not resident"))
        self.assertEqual(self.days(variables), ["2100-02-01", "2100-05-27"])

    def test_day_in_the_past(self):
        text, variables, _, _ = self.ask(CALCULATOR.replace("2100-", "2020-"))
        self.assertIn(deadline.PASSED, text.splitlines()[0])
        self.assertIn("2020-05-27: " + deadline.PASSED, variables["deadline_warning"])

    def test_a_day_passes_when_it_is_over_everywhere(self):
        samples = [
            ("ip_deadline", {"event": "madrid_ref_2"}, CALCULATOR.replace("2100-05-27", "2027-02-28").replace("2100-01-27", "2100-06-01")),
            ("ip_deadline", {"event": "paris_tm"}, "Last day: 2027-02-28 (Sunday)."),
            ("madrid_refusal_pack", {"irn": "1234567"}, pack("2027-02-28")),
        ]
        # 28 February begins first at UTC+14 (27 February, 10:00 UTC) and ends last at UTC-12 (1 March, 12:00 UTC).
        moments = [((2, 27, 9, 59), None), ((2, 27, 10, 0), "ENDS_NOW"), ((3, 1, 11, 59), "ENDS_NOW"), ((3, 1, 12, 0), "PASSED")]
        for time, expected in moments:
            moment = datetime(2027, *time, tzinfo=timezone.utc)
            for name, parameters, sample in samples:
                with self.subTest(time=time, tool=name, **parameters), mock.patch.object(Clock, "moment", moment):
                    text, variables, _, _ = run(name, parameters, sample)
                    for note in ("ENDS_NOW", "PASSED"):
                        self.assertEqual(getattr(deadline, note) in text, note == expected, note)
                        self.assertEqual(getattr(deadline, note) in variables["deadline_warning"], note == expected, note)

    def test_start_date_that_is_still_to_come(self):
        warning = "The date you gave, 2101-01-04, is still to come. Check the year."
        same = CALCULATOR.replace(OPPOSITION_NOTE, "Note: A refusal based on an opposition has the same period at this office.")
        for sample, basis in ((same, ""), (CALCULATOR, ""), (CALCULATOR, "ex_officio")):
            text, variables, _, _ = self.ask(sample, start_date="2101-01-04", refusal_basis=basis)
            self.assertEqual((text.splitlines()[0], variables["earliest_date"]), (warning, ""))
            self.assertTrue(variables["deadline_warning"].startswith(warning))
        typed = pack("2101-06-28", SAME_PERIOD_NOTE, title="CA")
        for irn, replies in (("", [typed]), ("1234567", [pack("2100-05-27", SAME_PERIOD_NOTE), typed]), ("1234567", [pack("2100-05-27"), Reply(503, {})])):
            lead, variables, _ = self.ask_pack(*replies, irn=irn, notification_date="2101-01-04")
            self.assertEqual((lead[0], variables["earliest_date"]), (warning, ""))
        # Other periods can be a plan: the day stays. The end of a registration often lies in the future.
        sample = "Last day: 2101-07-04 (Monday)."
        for event, start, expected in (("paris_tm", "2101-01-04", warning), ("tm_renewal_6", "2101-01-04", ""), ("custom", "2101-01-04", ""),
                                       ("paris_tm", "2100-01-22", warning.replace("2101-01-04", "2100-01-22")), ("paris_tm", "2100-01-21", "")):
            text, variables, _, _ = run("ip_deadline", {"event": event, "start_date": start}, sample)
            self.assertEqual(text, f"{expected}\n\n{sample}" if expected else sample)
            self.assertEqual((variables["deadline_warning"], variables["earliest_date"]), (expected, "2101-07-04"))

    def test_start_date_type_is_named(self):
        self.assertIn("2099-12-01 was read as the WIPO notification date. If it is the date printed on", self.ask(CALCULATOR)[0])
        self.assertIn("2099-12-01 was read as the date on the office's refusal letter.", self.ask(CALCULATOR, start_date_type="office_letter")[0])

    def test_other_events_stay_as_they_are(self):
        sample = "USPTO: Paris Convention\nLast day: 2100-12-21 (Tuesday). Moved forward."
        text, variables, _, _ = run("ip_deadline", {"event": "paris_tm"}, sample)
        self.assertEqual((text, variables["earliest_date"], variables["earliest_date_precision"]), (sample, "2100-12-21", "calculated"))

    def ask_pack(self, *replies, **parameters):
        """The lines above the answer, the variables and the sent bodies."""
        text, variables, _, sent = run("madrid_refusal_pack", {"irn": "1234567", "office": "CA", **parameters}, *replies)
        lead, _, rest = text.partition("\n\nWIPO Madrid Provisional Refusal")
        self.assertTrue(rest, "the answer of IPRwise follows unchanged")
        return lead.split("\n"), variables, sent

    def test_pack_in_each_wording(self):
        for note in (opposed("2100-01-27"), OPPOSED_IN_OTHER_WORDS):
            lead, variables, sent = self.ask_pack(pack("2100-05-27", note))
            self.assertTrue(lead[0].startswith("Earliest last day: 2100-01-27 (estimate), if the refusal is based on"), lead[0])
            self.assertEqual((variables["earliest_date"], self.days(variables)), ("2100-01-27", ["2100-01-27", "2100-05-27"]))
            self.assertEqual((variables["office"], variables["irn"], variables["mark"]), ("CA", "1234567", "MAVIKORU"))
            self.assertEqual((len(variables["goods_check"]), sent), (2, [{"irn": "1234567", "office": "CA"}]))

    def test_pack_without_opposition_information(self):
        lead, variables, _ = self.ask_pack(pack("2100-06-28"))
        self.assertEqual(lead[0], deadline.GENERAL_WARNING)
        self.assertEqual((variables["earliest_date"], self.days(variables)), ("", ["2100-06-28"]))

    def test_gazette_day_comes_after_the_earlier_day(self):
        lead, variables, _ = self.ask_pack(pack("2100-05-27", GAZETTE_NOTE.format("2100-06-14"), opposed("2100-01-27")))
        self.assertEqual(self.days(variables), ["2100-01-27", "2100-05-27", "2100-06-14"])
        self.assertIn("Last day: 2100-05-27 (estimate, earliest possible day), only if", lead[1])
        self.assertIn("and the letter arrived on the gazette day.", lead[2])

    def test_number_and_date_never_travel_together(self):
        _, _, sent = self.ask_pack(pack("2100-05-27"), pack("2100-06-28", title="CA"), notification_date=" 2099-12-31 ", refused_terms="shoes, boots; hats", target_language="tr")
        self.assertEqual(sent, [
            {"irn": "1234567", "office": "CA", "refused_terms": ["shoes, boots", "hats"], "target_language": "tr"},
            {"office": "CA", "notification_date": "2099-12-31"},
        ])
        _, _, sent = self.ask_pack(pack("2100-06-28", title="CA"), irn="", notification_date="2099-12-31")
        self.assertEqual(sent, [{"office": "CA", "notification_date": "2099-12-31"}])

    def test_typed_date_later_and_earlier_than_the_register(self):
        """An earlier day on record must not disappear behind a typed date, nor the other way round."""
        register, typed = "counted from the refusal in WIPO's register", "counted from the date you gave (2099-12-31)"
        for on_record, given, starts in (("2100-05-27", "2100-06-28", [register, typed]), ("2100-05-27", "2100-03-29", [typed, register])):
            lead, variables, _ = self.ask_pack(pack(on_record, SAME_PERIOD_NOTE), pack(given, SAME_PERIOD_NOTE, title="CA"), notification_date="2099-12-31")
            first, second = sorted((on_record, given))
            self.assertEqual(lead[:2], [f"Earliest last day: {first} (estimate), {starts[0]}.", f"Last day: {second} (estimate), {starts[1]}."])
            self.assertEqual((variables["earliest_date"], variables["earliest_date_applies_if"]), (first, starts[0]))
            self.assertEqual([(d["date"], d["applies_if"]) for d in variables["possible_last_days"]], [(first, starts[0]), (second, starts[1])])
        # With an opposition day in both answers all four days stand in one order, each with its condition and its source.
        lead, variables, _ = self.ask_pack(pack("2100-05-27", opposed("2100-01-27")), pack("2100-06-28", opposed("2100-02-26"), title="CA"), notification_date="2099-12-31")
        self.assertEqual(self.days(variables), ["2100-01-27", "2100-02-26", "2100-05-27", "2100-06-28"])
        self.assertEqual([typed in line for line in lead[:4]], [False, True, False, True])
        self.assertTrue(all("only if" in line for line in lead[1:4]))

    def test_one_day_once(self):
        both = "counted from the refusal in WIPO's register and from the date you gave (2099-12-01)"
        lead, variables, _ = self.ask_pack(pack("2100-05-27"), pack("2100-05-27", title="CA"), notification_date="2099-12-01")
        self.assertEqual(lead[:2], [deadline.GENERAL_WARNING, f"Last day: 2100-05-27 (estimate), only if {deadline.BY_OFFICE}, {both}."])
        self.assertEqual((sum(deadline.GENERAL_WARNING in line for line in lead), self.days(variables)), (1, ["2100-05-27"]))
        # The user confirms the gazette day: its day no longer depends on when the letter arrived.
        lead, variables, _ = self.ask_pack(pack("2100-05-27", GAZETTE_NOTE.format("2100-06-14")), pack("2100-06-14", title="CA"), notification_date="2099-12-15")
        self.assertEqual(self.days(variables), ["2100-05-27", "2100-06-14"])
        self.assertTrue(lead[2].endswith("counted from the date you gave (2099-12-15)."), lead[2])

    def test_second_request_fails(self):
        failures = (
            (Reply(429, {"error": "rate_limited", "message": "Daily limit reached: 300 calls a day."}), utils.DAILY_LIMIT),
            (Reply(400, {"error": "invalid_arguments", "message": 'Invalid notification_date: "2099-02-31". Use YYYY-MM-DD.'}), 'Invalid notification_date: "2099-02-31". Use YYYY-MM-DD.'),
            (Reply(503, {"error": "temporarily_unavailable"}), "IPRwise could not answer this call (HTTP 503). Try again later."),
            (RequestError(), "Could not reach www.iprwise.com (RequestError). Try again later."),
            (pack("", title="CA"), "IPRwise gave no last day for it."),
        )
        for reply, reason in failures:
            lead, variables, _ = self.ask_pack(pack("2100-05-27", SAME_PERIOD_NOTE), reply, notification_date="2099-02-31")
            self.assertEqual(lead[0], f"The date you gave (2099-02-31) could not be counted. {reason}")
            self.assertEqual(lead[1], "Last day: 2100-05-27 (estimate), counted from the refusal in WIPO's register.")
            self.assertEqual((variables["earliest_date"], self.days(variables)), ("", ["2100-05-27"]))
            self.assertTrue(variables["deadline_warning"].startswith(lead[0]))

    def test_no_refusal_on_record(self):
        lead, variables, _ = self.ask_pack(pack(""), pack("2100-06-28", SAME_PERIOD_NOTE, title="CA"), notification_date="2099-12-31")
        self.assertEqual(lead[0], "Last day: 2100-06-28 (estimate), counted from the date you gave (2099-12-31).")
        self.assertTrue(any(line.startswith("IPRwise found no dated refusal by CA in WIPO's register") for line in lead))
        self.assertEqual(variables["earliest_date"], "2100-06-28")
        lead, variables, _ = self.ask_pack(pack(""), Reply(503, {}), notification_date="2099-12-31")
        self.assertEqual((lead[1], self.days(variables)), (deadline.NO_DAY, []))

    def test_office_of_a_typed_date(self):
        """The newest refusal may not be on record yet, so the office on record is not taken for the typed date."""
        with mock.patch.object(utils.requests, "post") as post, self.assertRaisesRegex(ValueError, "^Name the refusing office too, for example US"):
            list(importlib.import_module("tools.madrid_refusal_pack").MadridRefusalPackTool()._invoke({"irn": "1234567", "notification_date": "2099-12-31"}))
        post.assert_not_called()

    def test_other_open_refusals(self):
        """Without an office the answer covers one of several open refusals, and another one can end earlier."""
        others = "Other open refusals on this registration, each with its own last day: JP (2099-10-05), CN. Give the office to see it."
        for day, line in (("2100-06-28", "Last day: 2100-06-28 (estimate), counted from the refusal by CA."), ("", deadline.NO_DAY)):
            answer = pack(day, SAME_PERIOD_NOTE).replace("\n\n1. ", f"\n{others}\n\n1. ", 1)
            lead, variables, sent = self.ask_pack(answer, office="")
            self.assertEqual(sent, [{"irn": "1234567"}])
            self.assertEqual(lead[0], "This answer covers only the refusal by CA. Other refusals of this registration are open and can have an earlier last day: JP (refusal of 2099-10-05), CN. Ask again for each office.")
            self.assertEqual(lead[1], line)
            self.assertEqual((variables["earliest_date"], self.days(variables)), ("", [day] if day else []))
            self.assertTrue(variables["deadline_warning"].startswith(lead[0]))

    def test_holder_in_the_country_of_the_office(self):
        """The register shows a German holder: the 2 months are the only period, for the typed date too."""
        new = pack("2100-03-01", "- " + seat("2100-03-01", " The register shows a holder address there, so this period is used."), title="IRN 1234567 · DE")
        other = pack("2100-05-03", "- Check first, seat of the holder: " + seat("2100-03-01", " WIPO records the holder in that country, so work to this shorter period."), GAZETTE_NOTE.format("2100-05-17"), title="IRN 1234567 · DE")
        for answer in (new, other):
            lead, variables, _ = self.ask_pack(answer, office="DE")
            self.assertEqual(self.days(variables), ["2100-03-01"])
            lead, variables, _ = self.ask_pack(answer, pack("2100-05-10", "- " + seat("2100-03-10"), title="DE"), office="DE", notification_date="2100-01-10")
            self.assertEqual(self.days(variables), ["2100-03-01", "2100-03-10"])
            self.assertTrue(all("(2 months), as WIPO's register shows, counted from" in line for line in lead[1:3]), lead)
            self.assertNotIn("not resident", " ".join(lead))
        # The day that counts from the gazette day stays if it is a day of the shorter period.
        _, variables, _ = self.ask_pack(new.replace("- Legal", GAZETTE_NOTE.format("2100-03-15") + "\n- Legal"), office="DE")
        self.assertEqual(self.days(variables), ["2100-03-01", "2100-03-15"])

    def test_json_has_no_day_without_its_condition(self):
        body = {"ok": True, "text": CALCULATOR, "content": [{"type": "text", "text": CALCULATOR}], "structuredContent": {"headlineLabel": "Last day", "headlineValue": "2100-05-27"}}
        text, _, data, _ = self.ask(Reply(200, body))
        self.assertEqual(next(iter(data)), "earliest_date")
        self.assertEqual((data["text"], data["content"][0]["text"]), (text, text))
        self.assertNotIn("structuredContent", data)

    def test_register_days_are_estimates(self):
        line = "1. CA · total refusal, notified 2099-12-01 · respond by 2100-05-19 · open"
        text, _, data, _ = run("madrid_mark", {"irn": "1234567"}, Reply(200, {"ok": True, "text": line, "structuredContent": {"items": [{"badge": "By 2100-05-19", "note": "respond by 2100-05-19"}]}}))
        self.assertTrue(text.startswith(deadline.GENERAL_WARNING))
        self.assertIn("respond by 2100-05-19 (estimate) · open", text)
        self.assertEqual(data["text"], text)
        self.assertNotRegex(json.dumps(data["structuredContent"]), r"2100-05-19(?! \(estimate)")
        closed = line.replace("open", "closed as refused final on 2100-06-01")
        self.assertTrue(run("madrid_mark", {"irn": "1234567"}, closed)[0].startswith("1. CA"))


if __name__ == "__main__":
    unittest.main()
