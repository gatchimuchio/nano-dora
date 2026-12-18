"""Synthetic lookup and record extraction tests, including every option order."""
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call import lookup


class LookupTests(unittest.TestCase):
    def check(self, q, args, desc, *, props=None, accept=True, extra=None, required=None):
        fields = {k: {"type": {str: "string", int: "integer", float: "number",
                               bool: "boolean", list: "array"}[type(v)]} for k, v in args.items()}
        fields.update(props or {})
        decl = {"name": "local", "description": desc, "parameters": {
            "type": "object", "properties": fields, "required": required or list(args)}}
        docs = [{"本文": json.dumps(decl)}]
        call = json.dumps({"name": "local", "arguments": args})
        responses = [call, "First alternative", "Another reply", extra or "Last reply"]
        for choices in permutations(responses):
            p = lookup.propose(q, choices, docs, "choice")
            if not accept:
                self.assertIsNone(p)
                continue
            self.assertIsNotNone(p)
            self.assertEqual(choices[p.index], call)
            self.assertTrue(lookup.verify(q, choices, docs, "choice", p))
            self.assertFalse(lookup.verify(q + "?", choices, docs, "choice", p))
            self.assertIsNone(lookup.propose(q, choices, docs + docs, "choice"))

    def test_english_pair(self):
        q = "Extract information from this text: ```My name is Vera. I am 26 years old. " \
            "My cousin Omar is two years younger than me.```"
        d = "Extract the name and age of each person."
        a = {"data": [{"name": ["Vera"], "age": [26]}, {"name": ["Omar"], "age": [24]}]}
        p = {"data": {"type": "array", "items": {"type": "object", "properties": {
            "name": {"type": "string"}, "age": {"type": "integer"}}}}}
        self.check(q, a, d, props=p)
        self.check(q.replace("younger", "older"), a, d, props=p, accept=False)
        self.check(q.replace("Omar", "Sara"), a, d, props=p, accept=False)
        self.check(q.replace("26", "2"), a, d, props=p, accept=False)
        self.check(q.replace("younger", "younger or older"), a, d, props=p, accept=False)
        self.check(q, {"data": a["data"][::-1]}, d, props=p, accept=False)
        for age in ([24, 24], [24.0], ["24"], [], [True], [28]):
            self.check(q, {"data": [a["data"][0], {"name": ["Omar"], "age": age}]}, d, props=p, accept=False)
        p["data"]["items"]["properties"]["age"]["type"] = "string"
        self.check(q, a, d, props=p, accept=False)

    def test_chinese_pair(self):
        q = "Please extract names and ages from this text: ```我叫王梅，今年31岁，我哥哥比我大两岁，叫王强。```"
        d = "Extract each person's name and age."
        p = {"data": {"type": "array", "items": {"type": "dict"}, "description": "Dictionaries of name and age"},
             "schema": {"type": "string", "default": "personal_info"}}
        a = {"data": [{"name": "王梅", "age": 31}, {"name": "王强", "age": 33}], "schema": "personal_info"}
        self.check(q, a, d, props=p)
        self.check(q.replace("哥哥", "弟弟"), a, d, props=p, accept=False)
        self.check(q.replace("大两岁", "大四岁"), a, d, props=p, accept=False)
        self.check(q.replace("比我", "比他"), a, d, props=p, accept=False)
        self.check(q, dict(a, schema="school"), d, props=p, accept=False)
        self.check(q, {"data": a["data"] + [a["data"][0]]}, d, props=p, accept=False)

    def test_project(self):
        q = "Show the 'Sky Blue' project that Rosa owns, including tasks and budget."
        a = dict(project_name="Sky Blue", include_tasks=True, include_financials=True)
        d = "Retrieve a project assigned to Rosa"
        self.check(q, a, d)
        self.check(q.replace("Rosa", "James"), a, d, accept=False)
        self.check(q.replace("tasks and ", "").replace("Sky Blue", "Tasks"),
                   dict(a, project_name="Tasks"), d, accept=False)
        self.check(q.replace("tasks and ", ""), a, d, accept=False)
        self.check(q, dict(a, project_name="Sky"), d, accept=False)
        self.check(q, dict(a, include_tasks=False), d, accept=False)

    def test_news_ambiguity(self):
        d = "Retrieve the latest news"
        p = {"location": {"type": "string", "description": "City, Country"}}
        a = dict(location="Madrid, Spain")
        q = "Give me recent news from Madrid"
        self.check(q, a, d, props=p)
        self.check(q, a, d, props=p, extra=json.dumps({"name": "other", "arguments": a}), accept=False)
        self.check(q, dict(location="Madrid, Portugal"), d, props=p, accept=False)
        self.check(q + ", Iowa", a, d, props=p, accept=False)
        self.check(q, a, d, props=p, required=["location", "date"], accept=False)
        p["location"]["enum"] = ["Barcelona, Spain"]
        self.check(q, a, d, props=p, accept=False)

    def test_calendar_window(self):
        d = "Search calendar records"
        q = "When is my next seminar from February 2 to March 8, 2028?"
        a = dict(search_string="seminar", start_date="2028-02-02", end_date="2028-03-08", include_recurring=True)
        p = {k: {"type": "string", "description": "YYYY-MM-DD"} for k in ("start_date", "end_date")}
        p["include_recurring"] = {"type": "boolean", "description": "Include recurring events"}
        self.check(q, a, d, props=p)
        self.check(q.replace("February 2", "February 30"), a, d, props=p, accept=False)
        self.check(q, dict(a, search_string="dinner"), d, props=p, accept=False)
        self.check(q, dict(a, end_date="2027-03-08"), d, props=p, accept=False)
        self.check(q, dict(a, include_recurring=False), d, props=p, accept=False)
        self.check(q.replace("seminar", "seminar on Tuesday"), dict(a, search_string="seminar on Tuesday"),
                   d, props=p, accept=False)

    def test_garment(self):
        d = "Search for products in a category"
        p = {"category": {"type": "string", "description": "Available categories include clothing"}}
        q = "Find a large blue jacket"
        a = dict(category="clothing", size="large", color="blue")
        self.check(q, a, d, props=p)
        self.check(q, dict(a, color="red"), d, props=p, accept=False)
        self.check(q + " under 50 dollars", a, d, props=p, accept=False)
        self.check(q, a, d, props=dict(p, item_name={"type": "string"}), accept=False)
        self.check("Baju ada ukuran M?", dict(category="clothing", size="M"), d, props=p)
        self.check("Baju ada ukuran S?", dict(category="clothing", size="M"), d, props=p, accept=False)

    def test_language_routing(self):
        d = "A multilingual language model"
        q = "Lassi kaise banaye?"
        p = {"q": {"type": "string", "description": "Input prompt"},
             "language": {"type": "string", "default": "Hindi", "enum": ["Hindi", "Arabic"]}}
        self.check(q, dict(q=q), d, props=p)
        self.check(q, dict(q="Lassi"), d, props=p, accept=False)
        p["language"]["default"] = "Arabic"
        self.check(q, dict(q=q), d, props=p, accept=False)

    def test_writing_temperature(self):
        q = "Please write a creative story about a whale."
        d = "English language model"
        p = {"q": {"type": "string", "description": "Prompt"},
             "temperature": {"type": "number", "default": 0.4,
                             "description": "Creativity from 0 (deterministic) to 1 (creative)"}}
        self.check(q, dict(q=q, temperature=0.6), d, props=p)
        for value in (0.2, 0.4, 1.1, -1):
            self.check(q, dict(q=q, temperature=value), d, props=p, accept=False)
        q = q.replace("creative", "short")
        self.check(q, dict(q=q, temperature=0.6), d, props=p, accept=False)
        q = q.replace("short", "less creative")
        self.check(q, dict(q=q, temperature=0.6), d, props=p, accept=False)

    def test_existing_and_create_if_missing(self):
        doc = "Creates a new Atlas project or opens an existing one in a directory."
        props = {"path": {"type": "string", "description": "Project directory path"},
                 "create_if_missing": {"type": "boolean", "default": False,
                                       "description": "Create a project if missing"}}
        q = "Please open the existing Atlas project in directory /Research/Notes."
        a = {"path": "/Research/Notes"}
        self.check(q, a, doc, props=props)
        self.check(q.replace("open", "initialize or open"), a, doc, props=props)
        create = q.replace("open the existing", "create a new")
        self.check(create, dict(a, create_if_missing=True), doc, props=props)
        self.check(create, a, doc, props=props, accept=False)
        self.check(q, dict(a, create_if_missing=True), doc, props=props, accept=False)
        for variant in (q.replace("Notes", "notes"), q.replace("Atlas", "Elsewhere"),
                        q.replace("open", "delete"), q + " Or remove it.", q + " In read-only mode."):
            self.check(variant, a, doc, props=props, accept=False)

    def test_timestamp_keeps_requested_zone(self):
        doc = "Return the current local time in ISO format."
        props = {"timezone": {"type": "string", "description": "Area/Location timezone"},
                 "include_date": {"type": "boolean", "description": "Include the date"}}
        args = {"timezone": "Asia/Tokyo", "include_date": True}
        q = "What time is it in 'Asia/Tokyo'?"
        self.check(q, args, doc, props=props)
        self.check(q, {"timezone": "Asia/Tokyo"}, doc, props=props)
        self.check(q, dict(args, timezone="Asia/Seoul"), doc, props=props, accept=False)
        self.check(q, args, "Store the current local time.", props=props, accept=False)
        self.check("Get the date and time for Asia/Tokyo.", args, doc, props=props)
        self.check("Get the date and time for Asia/Tokyo.", dict(args, include_date=False), doc,
                   props=props, accept=False)
        for bad in (q + " Also Asia/Seoul.", q.replace("time", "time tomorrow"),
                    q.replace("Tokyo'", "Tokyo"), "Do not " + q):
            self.check(bad, args, doc, props=props, accept=False)

    def test_product_model_and_color_are_separate_filters(self):
        doc = "Check stock availability in inventory."
        props = {"product_id": {"type": "string", "description": "Product identifier"},
                 "color": {"type": "string", "description": "Product color"}}
        q = "Please check whether the red Desk Lamp Q4 is available."
        args = {"product_id": "Desk Lamp Q4", "color": "red"}
        self.check(q, args, doc, props=props)
        self.check(q, dict(args, color="blue"), doc, props=props, accept=False)
        self.check(q, dict(args, product_id="Desk Lamp Q5"), doc, props=props, accept=False)
        for bad in (q.replace("red", "red or white"), q.replace("Q4", "Q5"),
                    q + " Order two.", "Do not " + q):
            self.check(bad, args, doc, props=props, accept=False)
        self.check(q, args, doc, props={**props, "brand": {"type": "string"}}, accept=False)
