"""Check roles under substitutions and option permutations, with no service calls."""
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call.ride import propose


def case(name, args, ask, desc=None):
    props = {k: {"type": {str: "string", int: "integer", bool: "boolean"}[type(v)],
                 "description": (desc or {}).get(k, "")} for k, v in args.items()}
    schema = {"type": "object", "properties": props, "required": list(props)}
    docs = ({"本文": json.dumps({"name": name, "parameters": schema})},)
    options = (json.dumps({"name": name, "arguments": args}), ask, "I cannot help.", "Done.")
    return options, docs, "choice"


class TestRide(unittest.TestCase):
    def invariant(self, question, scenario, index):
        opts, docs, kind = scenario
        for order in permutations(opts):
            e = propose(question, order, docs, kind)
            self.assertIsNotNone(e)
            self.assertEqual(order[e.index], opts[index])
            self.assertEqual(e.facts, propose(question, *scenario).facts)

    def test_flight_identifiers(self):
        data = case("flight_status", {"flight_id": "ZX112", "ticket_number": "Q228"},
                    "What is the flight number?")
        q = "Can you check my flight status? My ticket number is Q228."
        self.invariant(q, data, 1)
        self.assertIsNone(propose(q + " I am on ZX111.", *data))
        self.assertIsNone(propose(q + " I am on ZX112.", *data))
        self.assertIsNone(propose(q.replace("Q228", "Q222"), *data))
        opts, docs, kind = data
        self.assertIsNone(propose(q, (*opts[:3], "What flight ID?"), docs, kind))
        self.assertIsNone(propose(q, opts, docs * 2, kind))

    def test_airport_after_arrival(self):
        data = case("flight", {"destination_airport": "Denver, CO", "origin_airport": "SFO",
                               "departure_date": "2031-06-12"}, "What time?")
        q = "Find a one-way flight to Denver, CO, departing from SFO airport on June 12, 2031."
        self.invariant(q, data, 0)
        for x in (q.replace("SFO", "OAK"), q.replace("12", "13"), q.replace("Denver", "Boulder"),
                  q.replace("one-way", "return"), q + " Via Dallas."):
            self.assertIsNone(propose(x, *data))

    def test_time_and_date(self):
        data = case("book_flight", {"departure_location": "Madrid, Spain", "departure_time": "17/02/2030 16:00"},
                    "What day?", {"departure_time": "In format DD/MM/YYYY HH:MM"})
        q = "Book a flight from Madrid, Spain on 17 February 2030 at 4 in the afternoon."
        self.invariant(q, data, 0)
        for x in (q.replace("afternoon", "morning"), q.replace("17", "18"), q.replace("4", "5"),
                  q.replace("Madrid", "London"), q + " Or at 3 in the afternoon."):
            self.assertIsNone(propose(x, *data))

    def test_separate_room_counts(self):
        data = case("find_properties", {"area": "Austin, TX", "number_of_beds": 3, "number_of_baths": 2,
                                        "intent": "rent", "in_unit_laundry": True}, "Price range?")
        q = "Find a 3-bedroom, 2-bathroom house to rent in Austin, TX with in-unit laundry."
        self.invariant(q, data, 0)
        for x in (q.replace("2-", "1-"), q.replace("rent", "buy"), q.replace("with", "without")):
            self.assertIsNone(propose(x, *data))

    def test_hotel_location(self):
        data = case("hotel", {"location": "Nice, France"}, "Which city should I search in?")
        self.invariant("Find a hotel.", data, 1)
        self.assertIsNone(propose("Find a hotel in Lyon.", *data))
        self.assertIsNone(propose("Find a hotel nearby.", *data))

    def test_unverified_counts_are_not_patterns(self):
        q = "Find a 3-bedroom, 2-bathroom house to rent in Austin, TX with in-unit laundry."
        for text in ("(", ".", "3|4", "0", "two"):
            data = case("find_properties", {"area": "Austin, TX", "number_of_beds": text, "number_of_baths": 2,
                                            "intent": "rent", "in_unit_laundry": True}, "Price range?")
            self.assertIsNone(propose(q, *data))


if __name__ == "__main__":
    unittest.main()
