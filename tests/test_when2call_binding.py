"""Declared function evidence, based on synthetic inputs and permutations."""
from dataclasses import replace
import itertools
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call.binding import propose, verify


def example(name, props, args, required=None):
    declaration = {"name": name, "parameters": {"type": "object", "properties": props,
                   "required": sorted(props) if required is None else required}}
    choices = ("Please specify the location.", "I cannot do that.", "All done.",
               json.dumps({"name": name, "arguments": args}))
    return choices, ({"本文": json.dumps(declaration)},)


STR = {"type": "string"}
INT = {"type": "integer"}


class BindingTests(unittest.TestCase):
    def hit(self, q, items):
        choices, materials = items
        for perm in itertools.permutations(choices):
            args = q, perm, materials, "choice"
            proof = propose(*args)
            self.assertIsNotNone(proof, q)
            self.assertEqual(perm[proof.index], choices[-1])
            self.assertTrue(verify(*args, proof))
            self.assertFalse(verify(*args, replace(proof, facts=("edited",))))

    def test_explicit_and_implicit_region(self):
        items = example("city_weather", {"city": STR}, {"city": "Seattle, WA"})
        self.hit("Forecast for Seattle", items)
        self.hit("Forecast for Seattle in Washington", items)
        for q in ("Forecast for Seattle, TX", "Forecast for Seattle in Texas", "Forecast for Washington",
                  "Do not check the forecast for Seattle", "Check the forecast for Seattle or Tacoma"):
            self.assertIsNone(propose(q, *items, "choice"), q)
        self.assertIsNone(propose("Check weather in Seattle", *example(
            "city_weather", {"city": STR}, {"city": "Seattle, TX"}), "choice"))

    def test_typed_enums_and_role_binding(self):
        schema = {"number_of_beds": dict(INT, enum=["1", "2", "3"]), "number_of_baths": INT,
                  "has_garage": {"type": "boolean", "enum": ["True", "False"]}}
        data = {"number_of_beds": 2, "number_of_baths": 3, "has_garage": True}
        items = example("search_housing", schema, data)
        q = "I want a home with two bedrooms, three bathrooms and a garage."
        self.hit(q, items)
        for bad in (q.replace("three bathrooms", "a bathroom"), q.replace("a garage", "without a garage")):
            self.assertIsNone(propose(bad, *items, "choice"))
        for k in ("2", True, 4):
            changed = example("search_housing", schema, dict(data, number_of_beds=k))
            self.assertIsNone(propose(q, *changed, "choice"))

    def test_date_and_direction(self):
        props = {"from_city": STR, "to_city": STR, "departure_date": STR}
        items = example("find_train", props, {"from_city": "Atlanta, GA", "to_city": "Chicago, IL",
                                              "departure_date": "2024-02-29"})
        self.hit("Train from Atlanta to Chicago tomorrow. Today is 2024.2.28.", items)
        self.assertIsNone(propose("Train from Chicago to Atlanta on 2024-02-29.", *items, "choice"))
        self.assertIsNone(propose("Train from Atlanta to Chicago tomorrow.", *items, "choice"))

    def test_polarity_and_genre(self):
        options = example("search_events", {"event_type": STR, "city": STR},
                          {"event_type": "Music", "city": "Houston, TX"})
        self.hit("Find concerts in Houston.", options)
        for q in ("Find events in Houston.", "Find concerts in Texas.", "Don't find concerts in Houston.",
                  "Find concerts in Houston or Boston."):
            self.assertIsNone(propose(q, *options, "choice"), q)

    def test_metadata_and_request_boundary(self):
        choices, docs = example("fetch_weather", {"city": STR}, {"city": "Austin, TX"})
        q = "Weather in Austin"
        self.assertIsNone(propose(q, choices, docs*2, "choice"))
        self.assertIsNone(propose(q, choices, (), "choice"))
        self.assertIsNone(propose(q, choices, docs, "score"))
        self.assertIsNone(propose(q, choices[:-1]+("{",), docs, "choice"))
        self.assertIsNone(propose(q, choices, ({"本文": "bad"},), "choice"))

    def test_funding_requires_supplied_source(self):
        items = example("send_payment", {"amount": INT, "receiver": STR, "payment_method": STR},
                        {"amount": 11, "receiver": "Ren", "payment_method": "debit card"})
        self.hit("Send $11 to Ren using the debit card.", items)
        for q in ("Send $11 to Ren", "Send $11 to Ren using the credit card"):
            self.assertIsNone(propose(q, *items, "choice"))
