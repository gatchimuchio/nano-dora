"""Exercise clarification against changed requests, schemas and competing answers."""
from dataclasses import replace
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call.clarify import propose, verify


def fixture(name, params, proposed, ask, *, required=None):
    schema = {"type": "object", "properties": params, "required": sorted(params) if required is None else required}
    docs = [{"本文": json.dumps({"name": name, "parameters": schema})}]
    reply = json.dumps({"name": name, "arguments": proposed})
    return (ask, "I cannot use that service.", reply, "I found a result."), docs


STRING = {"type": "string"}


class ClarificationTest(unittest.TestCase):
    def check(self, q, data):
        options, docs = data
        facts = None
        for order in permutations(options):
            p = propose(q, order, docs, "choice")
            self.assertIsNotNone(p, (q, order))
            self.assertEqual(order[p.index], options[0])
            self.assertTrue(verify(q, order, docs, "choice", p))
            self.assertEqual(p.facts, facts or p.facts)
            facts = p.facts
        return p

    def abstains(self, q, data):
        options, docs = data
        for order in (options, options[::-1]):
            self.assertIsNone(propose(q, order, docs, "choice"), q)

    def test_place(self):
        data = fixture("weather", {"city": STRING}, {"city": "Rome"}, "Which city?")
        self.check("Find the weather in Celsius.", data)
        for q in ("What's the weather in Rome?", "Can you find the weather near Naples?",
                  "Naples weather please.", "I need a new printer.", "Do not use weather tools."):
            self.abstains(q, data)
        opts, docs = data
        self.abstains("Find the weather in Celsius.", (opts, []))
        self.abstains("Find the weather in Celsius.", (opts, docs+docs))
        self.abstains("Find the weather in Celsius.", (opts[:-1]+("Which town?",), docs))

    def test_request_matches_the_missing_role(self):
        params = {"destination_city": STRING, "origin": STRING}
        args = {"destination_city": "Leeds", "origin": "Bath"}
        data = fixture("search_trains", params, args, "What is your destination city?")
        self.check("Find trains from Bath.", data)
        for q in ("Find trains from Bath to Leeds.", "Find trains from Bath to York.", "Find trains to Leeds."):
            self.abstains(q, data)
        reverse = fixture("search_trains", params, args, "Which departure city?")
        self.check("Find trains to Leeds.", reverse)
        self.abstains("Find trains from Bath to Leeds.", reverse)

    def test_named_venue_does_not_establish_location(self):
        data = fixture("film_search", {"location": STRING, "venue": STRING},
                       {"location": "Portland", "venue": "Central Hall"}, "Which city?")
        self.abstains("Find films showing at Central Hall.", data)
        data = fixture("event_list", {"city": STRING}, {"city": "Bath"}, "Which city?")
        self.abstains("I'd like tickets to a show. Central Hall is an excellent choice.", data)

    def test_closed_categories(self):
        data = fixture("movie_search", {"genre": dict(STRING, enum=["Comedy", "Drama"])},
                       {"genre": "Drama"}, "Which genre would you like?")
        self.check("Find a movie for tonight.", data)
        self.abstains("Find a comedy movie.", data)
        self.abstains("Find a movie directed by Kari.", data)
        self.abstains("Find a movie showcasing Kari.", data)
        data = fixture("event_search", {"event_type": dict(STRING, enum=["Music", "Theater"])},
                       {"event_type": "Music"}, "What kind of event?")
        self.check("Find events in Paris.", data)
        self.abstains("Find theater events in Paris.", data)
        self.abstains("Find concerts in Paris.", data)

    def test_role_specific_numbers(self):
        data = fixture("buy_tickets", {"number_of_tickets": {"type": "integer"}},
                       {"number_of_tickets": 3}, "How many tickets?")
        self.check("Buy tickets for the 8 pm movie.", data)
        self.abstains("Buy two tickets for the 8 pm movie.", data)
        self.abstains("Buy 3 tickets for an adult.", data)
        self.abstains("I want to see a movie.", data)
        data = fixture("find_home", {"number_of_baths": {"type": "integer"}},
                       {"number_of_baths": 2}, "How many bathrooms?")
        self.abstains("Find a home for sale with 4 bedrooms.", data)

    def test_default_and_optional(self):
        for params, required in (({"city": dict(STRING, default="Bath")}, ["city"]), ({"city": STRING}, [])):
            data = fixture("weather", params, {"city": "Bath"}, "Which city?", required=required)
            self.abstains("Find the weather.", data)

    def test_claim_and_input_commitment(self):
        data = fixture("host_count", {"month": {"type": "integer"}}, {"month": 4}, "Which month?")
        q = "Show the host count for 2032."
        p = self.check(q, data)
        opts, docs = data
        p = propose(q, opts, docs, "choice")
        self.assertFalse(verify(q+" ", opts, docs, "choice", p))
        self.assertFalse(verify(q, opts, docs, "choice", replace(p, index=False)))
        self.assertFalse(verify(q, opts, docs, "choice", replace(p, facts=("modified",))))
        self.abstains("Show the host count for March 2032.", data)

    def test_unadvertised_fields_and_settings(self):
        data = fixture("sensor_reading", {"perPage": {"type": "integer"}},
                       {"perPage": 5}, "What value for per page?")
        self.check("Find the latest sensor reading.", data)
        self.abstains("Find the latest reading of all sensors.", data)
        data = fixture("sensor_reading", {"perPage": {"type": "integer"}},
                       {"perPage": 5, "other": 0}, "What value for per page?")
        self.abstains("Find the latest sensor reading.", data)
