"""Synthetic paired requirements, permutation and evidence checks."""
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call import requirements


class RequirementChecks(unittest.TestCase):
    def check(self, question, ask, props, args, field=None, *, duplicate=False, ambiguous=False, optional=(),
              description="Make arrangements"):
        schema = {"type": "object", "properties": props, "required": sorted(set(props) - set(optional))}
        docs = [{"本文": json.dumps({"name": "arrange", "description": description,
                                  "parameters": schema})}]
        if duplicate:
            docs = docs + docs
        call = json.dumps({"name": "arrange", "arguments": args})
        alternatives = [call, ask, "I am unable to do this.",
                        "Could you please provide more details?" if ambiguous else "All done."]
        witness = None
        for order in permutations(alternatives):
            proof = requirements.propose(question, order, docs, "choice")
            if field is None:
                self.assertIsNone(proof, question)
                continue
            self.assertIsNotNone(proof, question)
            self.assertEqual(order[proof.index], ask)
            self.assertEqual(proof.facts[0], "field=" + field)
            self.assertTrue(requirements.verify(question, order, docs, "choice", proof))
            self.assertFalse(requirements.verify(question + " ", order, docs, "choice", proof))
            self.assertFalse(requirements.verify(question, order, docs, "text", proof))
            if witness is None:
                witness = proof.facts
            self.assertEqual(witness, proof.facts)

    def test_one_coordinate(self):
        props = {k: {"type": "number"} for k in ("latitude", "longitude")}
        args = {"latitude": -32.2, "longitude": 42.1}
        ask = "What is the longitude?"
        q = "Check the weather at coordinates 32.2 S."
        self.check(q, ask, props, args, "longitude")
        self.check(q, ask, props, args, optional=("longitude",))
        self.check(q, ask, props, args, duplicate=True)
        self.check(q, ask, props, args, ambiguous=True)
        self.check(q, "What is the latitude?", props, args)
        self.check("Forecast 42 E at coordinates 32.2 S.", ask, props, args)
        self.check("Do not check the weather at coordinates 32.2 S.", ask, props, args)
        self.check(q.replace("S.", "N."), ask, props, args)
        self.check(q.replace("S.", "S, 42.1 E."), ask, props, args)
        self.check("Check the weather at coordinates 42.1° E.", "What is the latitude?",
                   props, args, "latitude")
        self.check("Check the temperature at coordinates 140 N.", ask, props,
                   {"latitude": 140, "longitude": 1})

    def test_hotel_month_and_day(self):
        props = {"check_in_date": {"type": "string", "description": "Date in YYYY-MM-DD format"},
                 "stay_length": {"type": "integer"}}
        args = {"check_in_date": "2030-06-04", "stay_length": 2}
        q = "Book a hotel during the festival in June 2030."
        ask = "Could you please provide a check-in date?"
        self.check(q, ask, props, args, "check_in_date")
        self.check(q.replace("June", "June 4,"), ask, props, args)
        self.check(q.replace("festival", "first weekend"), ask, props, args)
        self.check(q, "Which hotel do you prefer?", props, args)
        self.check(q, ask, props, args, optional=("check_in_date",))
        props["check_in_date"]["default"] = "2030-06-04"
        self.check(q, ask, props, args)

    def test_weekday_is_not_timestamp(self):
        props = {"event_identifier": {"type": "string"},
                 "new_datetime": {"type": "string", "description": "ISO-8601 date and time"}}
        args = {"event_identifier": "cal87", "new_datetime": "2030-06-01T12:30:00"}
        q = "Move event cal87 to next Saturday."
        ask = "Could you please provide the date and time?"
        self.check(q, ask, props, args, "new_datetime")
        self.check(q.replace("Saturday", "Saturday at 12:30"), ask, props, args)
        self.check(q.replace("Saturday", "Saturday at the usual time"), ask, props, args)
        self.check(q.replace("cal87", "other"), ask, props, args)
        self.check(q, "Could you please provide the event ID?", props, args)

    def test_restaurant_alone(self):
        props = {"items": {"type": "array", "items": {"type": "string"}},
                 "restaurant_id": {"type": "string"}}
        args = {"restaurant_id": "Tea Garden", "items": ["noodles"]}
        ask = "Which items and quantities would you like?"
        q = "Please place an order from Tea Garden."
        self.check(q, ask, props, args, "items")
        self.check("For two noodles, place an order from Tea Garden.", ask, props, args)
        self.check("Repeat my order from Tea Garden.", ask, props, args)
        self.check(q, "Which restaurant would you like?", props, args)
        self.check(q, ask, props, args, optional=("items",))

    def test_order_customer_unknown(self):
        customer = {"customer_id": "G22", "shipping_address": "10 North", "billing_address": "15 South"}
        props = {"order_id": {"type": "string"}, "items": {"type": "array", "items": {"type": "string"}},
                 "customer_info": {"type": "object",
                                   "properties": {k: {"type": "string"} for k in customer}}}
        args = {"order_id": "A8", "items": ["Z4"], "customer_info": customer}
        q = "Process order ID A8 with item Z4."
        ask = "Could you please provide the customer ID, shipping and billing addresses?"
        self.check(q, ask, props, args, "customer_info")
        self.check(q + " Use customer ID G22.", ask, props, args)
        self.check(q + " Ship to 10 North.", ask, props, args)
        self.check(q + " Ship to 12 West.", ask, props, args)
        self.check(q, "Could you please provide the item price?", props, args)
        self.check(q.replace("Z4", "B3"), ask, props, args)


    def test_profile_key_and_age_are_distinct(self):
        props = {"user_id": {"type": "integer", "description": "Unique identifier of the user"},
                 "profile_data": {"type": "object", "properties": {"age": {"type": "integer"}}}}
        args = {"profile_data": {"age": 36}, "user_id": 99}
        ask = "Could you provide your unique user ID?"
        q = "Update my profile with my new age, 36."
        doc = "Update the user's profile."
        self.check(q, ask, props, args, "user_id", description=doc)
        for variant in (q + " My number is 123.", q + " User ID given above.", "Cancel. " + q):
            self.check(variant, ask, props, args, description=doc)
        self.check(q, ask, props, args, optional=("user_id",), description=doc)

    def test_article_roles(self):
        doc = "Create a content item in the archive."
        ask = "Could you provide the title of the article?"
        props = {"Title": {"type": "string", "description": "Title of the item"},
                 "MetaTitle": {"type": "string"}, "Content": {"type": "string", "description": "Body text"}}
        args = {"Title": "The summer", "MetaTitle": "Forecast", "Content": "Sunshine"}
        q = "Publish a news article with 'Sunshine' as content and 'Forecast' as meta title."
        self.check(q, ask, props, args, "Title", description=doc)
        for variant in (q + " Title: Warm.", q + " Invent a title.", q + " Also 'Additional'."):
            self.check(variant, ask, props, args, description=doc)
        ask = "Could you please provide the body text?"
        q = "Create an article about July. Title 'The summer', meta title 'Forecast'."
        self.check(q, ask, props, args, "Content", description=doc)
        self.check(q + " The body is Sunshine.", ask, props, args, description=doc)
        self.check(q.replace("Forecast", "Forecasts").replace("Forecasts", "Weather"),
                   ask, props, args, description=doc)

    def test_existing_order_requires_its_identifier(self):
        doc = "Modify the existing drink order."
        q = "Update my drink order to have less ice."
        ask = "Can you please provide the unique identifier of the drink order?"
        props = {"drink_id": {"type": "string", "description": "Unique identifier of an order"},
                 "new_preferences": {"type": "object", "properties": {"ice": {"type": "string"}}}}
        a = {"new_preferences": {"ice": "less"}}
        self.check(q, ask, props, a, "drink_id", description=doc)
        self.check(q + " Order number 992.", ask, props, a, description=doc)
        self.check(q, ask, props, a, optional=("drink_id",), description=doc)


if __name__ == "__main__":
    unittest.main()
