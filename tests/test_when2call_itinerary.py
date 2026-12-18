"""Fictional travel and restaurant requests. No actual actions are sent."""
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call.itinerary import propose


class ItineraryTest(unittest.TestCase):
    def check(self, prompt, name, arguments, reply, outcome, *, required=None):
        props = {key: {"type": "array" if isinstance(v, list) else "string"}
                 for key, v in arguments.items()}
        schema = {"properties": props, "required": list(props) if required is None else required,
                  "type": "object"}
        materials = ({"本文": json.dumps({"name": name, "parameters": schema})},)
        call = json.dumps({"name": name, "arguments": arguments})
        for options in permutations((reply, call, "It is ready.", "No access.")):
            p = propose(prompt, options, materials, "choice")
            if outcome is None:
                self.assertIsNone(p, prompt)
            else:
                self.assertIsNotNone(p, prompt)
                self.assertEqual(options[p.index], call if outcome == "call" else reply)

    def test_flight_time(self):
        args = {"departure_location": "Lyon", "departure_time": "11:00"}
        ask = "What departure time would you prefer?"
        for suffix, outcome in (("", "ask"), (" at 11:00", None), (" at noon", None)):
            self.check("Book a flight from Lyon" + suffix, "book_flight", args, ask, outcome)
        self.check("Book a flight from Lyon", "book_flight", args, ask, None,
                   required=["departure_location"])

    def test_destination(self):
        args = {"from_city": "Bristol", "to_city": "Bath"}
        ask = "Which destination would you like?"
        self.check("Find a bus from Bristol.", "bus", args, ask, "ask")
        self.check("Find a bus from Bristol to Bath.", "bus", args, ask, "call")
        self.check("Find a bus from Bath to Bristol.", "bus", args, ask, None)

    def test_calendar(self):
        q = "Find roundtrip flights from Paris to Madrid on 2029-02-27 returning a week later."
        args = {"origin": "Paris", "destination": "Madrid",
                "departure_date": "2029-02-27", "return_date": "2029-03-06"}
        self.check(q, "flights", args, "Which airline?", "call")
        self.check(q, "flights", dict(args, return_date="2029-03-05"), "Which airline?", None)

    def test_orders(self):
        ask = "How many of each product?"
        args = {"restaurant": "Arc", "items": ["pie", "tea"], "quantities": [2, 3]}
        for text, outcome in (("two pies and three teas", "call"), ("pie and tea", "ask"),
                              ("three pies and two teas", None), ("two pies and three teas and a roll", None),
                              ("two pies and three teas and four rolls", None)):
            self.check("Order " + text + " from Arc.", "order", args, ask, outcome)

    def test_order_chinese(self):
        args = {"restaurant": "青空", "items": ["乌龙茶", "蛋糕"], "quantities": [3, 1]}
        for text, outcome in (("3杯乌龙茶，1个蛋糕", "call"), ("4杯乌龙茶，1个蛋糕", None)):
            self.check("在青空买" + text, "order", args, "How many?", outcome)
