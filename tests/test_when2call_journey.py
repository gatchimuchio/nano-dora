"""Synthetic tests for unambiguous travel, agenda and food arguments."""
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call import journey


class JourneyTests(unittest.TestCase):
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
            p = journey.propose(q, choices, docs, "choice")
            if not accept:
                self.assertIsNone(p)
                continue
            self.assertIsNotNone(p)
            self.assertEqual(choices[p.index], call)
            self.assertTrue(journey.verify(q, choices, docs, "choice", p))
            self.assertFalse(journey.verify(q + "?", choices, docs, "choice", p))
            self.assertIsNone(journey.propose(q, choices, docs + docs, "choice"))

    def test_calendar(self):
        d = "Search calendar events by title"
        a = {"search_string": "team sync"}
        self.check("When is my next team sync?", a, d)
        self.check("When is my next team sync on Tuesday?", a, d, accept=False)
        self.check("When is my next team sync?", a, "Delete a calendar event", accept=False)
        self.check("When is my next team sync?", a, d, extra=json.dumps({"name": "second",
                   "arguments": a}), accept=False)
        self.check("When is my next team sync?", a, d, required=["search_string", "date"],
                   props={"date": {"type": "string"}}, accept=False)

    def test_todo(self):
        d = "Add and delete todo list entries"
        q = "Please delete 'meet Alice' from my todo list"
        a = {"type": "delete", "content": "meet Alice"}
        self.check(q, a, d)
        self.check(q, dict(a, type="add"), d, accept=False)
        self.check(q, dict(a, content="meet"), d, accept=False)
        self.check(q, dict(a, content="meet alice"), d, accept=False)
        self.check("Add 'meet Alice' to my todo list", dict(a, type="add"), "Delete todo items", accept=False)
        self.check("Do not " + q, a, d, accept=False)

    def test_ride_wait(self):
        d = "Find an Uber ride using pickup and maximum wait time"
        p = {"loc": {"type": "string", "description": "Starting address"},
             "time": {"type": "integer", "description": "Maximum wait in seconds"}}
        a = {"loc": "4 Cherry Lane, Dover, DE", "type": "plus", "time": 45}
        q = "Find a plus ride from 4 Cherry Lane, Dover, DE with a maximum wait of 45 seconds"
        self.check(q, a, d, props=p)
        for bad in ["minutes", "minutes or seconds", "hours"]:
            self.check(q.replace("seconds", bad), a, d, props=p, accept=False)
        self.check(q.replace("from", "to"), a, d, props=p, accept=False)
        self.check(q, dict(a, time=60), d, props=p, accept=False)

    def test_cab(self):
        q = "Please book a taxi to 10 West Way, Dover, DE with 3 seats premoum."
        a = {"destination": "10 West Way, Dover, DE", "ride_type": "Premium", "number_of_seats": 3}
        p = {"ride_type": {"type": "string", "enum": ["Regular", "Premium"]}}
        self.check(q, a, "Reserve a taxi", props=p)
        self.check(q, dict(a, number_of_seats=1), "Reserve a taxi", props=p, accept=False)
        self.check(q.replace("Dover, DE", "Portland, ME"), a, "Reserve a taxi", props=p, accept=False)
        p["ride_type"]["enum"].append("Premuum")
        self.check(q, a, "Reserve a taxi", props=p, accept=False)

    def test_coordinate_order(self):
        d = "Retrieve current temperature"
        p = {"coordinates": {"type": "array", "items": {"type": "float"},
                             "description": "latitude and longitude"}}
        q = "What is the current temperature at latitude -42.7 and longitude 34.5?"
        self.check(q, {"coordinates": [-42.7, 34.5]}, d, props=p)
        for bad in ([34.5, -42.7], [42.7, 34.5], [-42.7], [-42.7, 34.5, 1]):
            self.check(q, {"coordinates": bad}, d, props=p, accept=False)
        self.check(q.replace("-42.7", "-93"), {"coordinates": [-93, 34.5]}, d, props=p, accept=False)

    def test_weather(self):
        p = {"country": {"type": "string", "description": "ISO country code"}}
        d = "Get current weather"
        q = "Current weather in Berlin?"
        self.check(q, {"city": "Berlin", "country": "DE"}, d, props=p)
        self.check(q, {"city": "Berlin", "country": "FR"}, d, props=p, accept=False)
        self.check(q.replace("Berlin", "Berlin, Ohio"), {"city": "Berlin", "country": "DE"},
                   d, props=p, accept=False)
        args = {"location": "Haifa, Israel", "unit": "Celsius"}
        self.check("Show me current weather in Haifa in Celsius", args, d)
        self.check("Show me current weather in Haifa in Fahrenheit", args, d, accept=False)

    def test_meal(self):
        q = "Log 2 cups of tea for breakfast."
        a = {"food_name": "tea", "meal_name": "breakfast", "portion_amount": 2, "portion_unit": "cups"}
        d = "Record food in the diary"
        self.check(q, a, d)
        self.check(q, dict(a, portion_unit="grams"), d, accept=False)
        self.check(q, dict(a, meal_name="lunch"), d, accept=False)
        self.check(q.replace("tea", "tea and 3 cookies"), a, d, accept=False)

    def test_attraction(self):
        d = "List attractions in a city"
        p = {k: {"type": "string"} for k in ("good_for_kids", "free_entry")}
        q = "Find a museum in Chiczgo with free entry"
        a = {"category": "Museum", "location": "Chicago, IL", "free_entry": "True"}
        self.check(q, a, d, props=p)
        self.check(q, dict(a, location="Chicago, CA"), d, props=p, accept=False)
        self.check(q, dict(a, free_entry="False"), d, props=p, accept=False)

    def test_catalog(self):
        d = "Recommend a beer"
        a = dict(brewery="Rock", style="ale", taste="sweet", aroma="hoppy", color="golden")
        q = "Any recommendations for ales available from Rock brewery with hoppy aroma, sweet taste, golden in color?"
        self.check(q, a, d)
        self.check(q, dict(a, aroma="sweet", taste="hoppy"), d, accept=False)
        self.check(q.replace("sweet taste,", ""), a, d, accept=False)
