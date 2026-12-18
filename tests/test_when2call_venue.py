"""Use synthetic locations and changed constraints; never initiate a request."""
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call import venue


class VenueChecks(unittest.TestCase):
    def case(self, description, question, args, result, ask="Which other filters?",
             specs=None, required=None):
        props = {}
        for k, v in args.items():
            props[k] = {"type": {int: "integer", float: "float", bool: "boolean"}.get(type(v), "string")}
        props.update(specs or {})
        schema = {"type": "object", "properties": props, "required": list(args) if required is None else required}
        tool = {"name": "candidate", "parameters": schema, "description": description}
        docs = [{"本文": json.dumps(tool)}]
        cmd = json.dumps({"name": "candidate", "arguments": args})
        replies = [cmd, ask, "The result is ready.", "I am unable to help."]
        for opts in permutations(replies):
            proposal = venue.propose(question, opts, docs, "choice")
            if result is None:
                self.assertIsNone(proposal, question)
            else:
                self.assertIsNotNone(proposal, question)
                self.assertEqual(opts[proposal.index], replies[result])
                self.assertTrue(venue.verify(question, opts, docs, "choice", proposal))
                self.assertFalse(venue.verify("Never " + question, opts, docs, "choice", proposal))

    def test_attraction_filters(self):
        args = dict(location="Madrid, Spain", category="Museum", free_entry="True", good_for_kids="True")
        q = "Find free museums in Madrid suitable for children"
        self.case("Attractions", q, args, 0)
        self.case("Attractions", q.replace("museums", "parks"), args, None)
        self.case("Attractions", q.replace("Madrid", "Paris"), args, None)
        self.case("Attractions", q.replace("free", "paid entry"), args, None)
        self.case("Attractions", q, dict(args, location="Madrid, Italy"), None)
        self.case("Attractions", q, dict(args, good_for_kids="False"), None)
        self.case("Attractions", "Find a free museum", args, 1, "Which city?")
        self.case("Attractions", "Find a free museum near me", args, None, "Which city?")

    def test_coordinates(self):
        args = dict(latitude=-25.5, longitude=34.7)
        q = "What's the weather forecast at 25.5 S, 34.7 E?"
        self.case("Weather forecast", q, args, 0)
        self.case("Weather forecast", q.replace(" S", " N"), args, None)
        self.case("Weather forecast", q.replace(" E", " W"), args, None)
        self.case("Weather forecast", q.replace("25.5", "99"), dict(args, latitude=-99), None)
        self.case("Weather forecast", q.replace(" E", " N"), args, None)
        self.case("Weather forecast", q + " Use imperial units", args, None)

    def test_country_code(self):
        args = dict(city="Tokyo", country="JP")
        self.case("Current weather", "Current weather in Tokyo, Japan?", args, 0)
        self.case("Current weather", "Current weather in Tokyo, Italy?", args, None)
        self.case("Current weather", "Current weather in Japan?", args, None)

    def test_minimum_rating(self):
        args = dict(where_to="Berlin, Germany", number_of_adults=1, rating=4.4)
        q = "Find a house in Berlin rated 4.4 or higher for one person"
        self.case("Find house", q, args, 0)
        self.case("Find house", q, dict(args, rating=4.2), None)
        self.case("Find house", q.replace("one person", "two people"), args, None)
        self.case("Find house", q.replace("higher", "lower"), args, None)

    def test_minor_units(self):
        args = dict(receiver="Contact", amount=2745, private_visibility=True)
        spec = {"amount": {"type": "integer", "description": "Amount in cents for USD."}}
        q = "Make a private payment request to Contact for $27.45"
        self.case("Payment request", q, args, 0, specs=spec)
        self.case("Payment request", q, args, None)
        self.case("Payment request", q, dict(args, amount=2746), None, specs=spec)
        self.case("Payment request", q.replace("Contact", "Alice"), args, None, specs=spec)
        self.case("Payment request", q.replace("private", "public"), args, None, specs=spec)
        self.case("Payment request", q + " and $8", args, None, specs=spec)

    def test_directed_bus_trip(self):
        args = dict(from_city="Boston, MA", to_city="Chicago, IL", departure_date="2027-06-04",
                    num_passengers=3)
        q = "Find a bus for three people from Boston to Chicago on 2027-06-04"
        self.case("Bus itinerary", q, args, 0)
        self.case("Bus itinerary", q.replace("three", "four"), args, None)
        self.case("Bus itinerary", q.replace("Boston to Chicago", "Chicago to Boston"), args, None)
        self.case("Bus itinerary", q.replace("2027-06-04", "2027-06-05"), args, None)
        self.case("Bus itinerary", q.replace("Chicago", "Chicago, TX"), args, None)

    def test_missing_company(self):
        q = "请查询所有未解决的工单，最多5个。"
        self.case("Company support tickets", q, {"customer": "商店"}, 1, "Which company?")
        self.case("Company support tickets", q.replace("所有", "商店的所有"),
                  {"customer": "商店"}, None, "Which company?")


if __name__ == "__main__":
    unittest.main()
