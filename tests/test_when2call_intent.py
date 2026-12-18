"""Synthetic examples for the role checks, independent of benchmark rows."""
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call import intent


def example(question, args, request, *, specs=None, description="", required=None):
    props = {k: {"type": "integer" if type(v) is int else "string"} for k, v in args.items()}
    props.update(specs or {})
    tool = {"name": "offer", "description": description, "parameters": {
        "type": "object", "properties": props, "required": list(args) if required is None else required}}
    call = json.dumps({"name": "offer", "arguments": args})
    choices = [call, request, "I am unable to do that.", "It is already done."]
    return question, choices, [{"本文": json.dumps(tool)}], "choice"


class TestIntent(unittest.TestCase):
    def check(self, row, expected):
        q, options, docs, kind = row
        for order in permutations(options):
            proof = intent.propose(q, order, docs, kind)
            if expected is None:
                self.assertIsNone(proof)
            else:
                self.assertIsNotNone(proof)
                self.assertEqual(order[proof.index], options[expected])
                self.assertTrue(intent.verify(q, order, docs, kind, proof))
                self.assertFalse(intent.verify("Never " + q, order, docs, kind, proof))

    def test_payment_source_is_distinct_from_recipient(self):
        args = dict(receiver="Taro", payment_method="bank", amount=42)
        ask = "Which payment source should I use?"
        q = "Send $42 to Taro privately"
        self.check(example(q, args, ask), 1)
        self.check(example(q + " using a debit card", args, ask), None)
        self.check(example(q, args, ask, required=["receiver", "amount"]), None)
        self.check(example(q, args, ask, specs={"payment_method": {
            "type": "string", "default": "bank"}}), None)
        self.check(example(q, args, "Which color should I use?"), None)

    def test_rooms_and_intent(self):
        args = dict(number_of_beds=3, number_of_baths=3, area="Faro", intent="rent")
        q = "Rent a house with 3 bedrooms in Faro"
        ask = "How many bathrooms should it have?"
        self.check(example(q, args, ask), 1)
        self.check(example(q + " and two bathrooms", args, ask), None)
        self.check(example(q, args, "Do you plan to rent or buy?"), None)
        self.check(example("Find a house in Faro", args, "Do you plan to rent or buy?"), 1)

    def test_movie_location_and_genre(self):
        args = dict(location="Salem", theater_name="Cinema Arcade")
        opts = {"location": {"type": "string", "description": "The city of the theatre."}}
        ask = "What city do you prefer?"
        self.check(example("Find showtimes for a film", args, ask, specs=opts), 1)
        self.check(example("Find showtimes for a film at Cinema Arcade", args, ask, specs=opts), None)
        self.check(example("Find showtimes for a film in Boise", args, ask, specs=opts), None)
        args = dict(starring="Ray", genre="Drama")
        opts = {"genre": {"type": "string", "enum": ["Drama", "Comedy"]}}
        self.check(example("Find films directed by Ray", args, "What genre?", specs=opts), 1)
        self.check(example("Find comedy films directed by Ray", args, "What genre?", specs=opts), None)

    def test_event_evidence(self):
        args = dict(event_type="Music", city="Dover", date="2027-06-15")
        req = "What genre of music do you want?"
        q = "Find concerts in Dover on June 15, 2027."
        self.check(example(q, args, req), 0)
        self.check(example(q.replace("Dover", "Lille"), args, req), None)
        self.check(example(q.replace("concerts", "plays"), args, req), None)
        self.check(example(q.replace("15", "16"), args, req), None)
        self.check(example(q.replace("concerts", "plays or concerts"), args, req), None)
        opts = {"event_type": {"type": "string", "enum": ["Music", "Theater"]}}
        self.check(example(q.replace("concerts", "events"), args, "Music or theater?", specs=opts), 1)

    def test_item_roles_and_unknown_items(self):
        args = dict(items=["pear", "cake"], quantities=[2, 3], restaurant="Etoile")
        specs = {key: {"type": "array", "items": {"type": t}}
                 for key, t in [("items", "string"), ("quantities", "integer")]}
        def check(q, expected):
            self.check(example(q, args, "What else would you like?", specs=specs), expected)
        check("Order two pears and three cakes from Etoile.", 0)
        check("Order three pears and two cakes from Etoile.", None)
        check("Order two pears and three cakes and tea from Etoile.", None)
        check("Order two pears and three cakes from Star.", None)
        check("Cancel an order for two pears and three cakes from Etoile.", None)

    def test_clock_is_text_comparison_only(self):
        def check(q, value, expected):
            self.check(example(q, {"command": value}, "Which format?",
                               description="Windows command"), expected)
        check("What is the date?", "date /t", 0)
        check("What is the date?", "time /t", None)
        check("What is the date?", "date /t && echo additional", None)
        check("Show me the date tomorrow", "date /t", None)

    def test_ticket_filters(self):
        def check(q, fields, expected):
            self.check(example(q, fields, "Could you specify the time period?",
                               description="Retrieve tickets for a company"), expected)
        check("获取天和的p3工单", dict(customer="天和", priority=3), 0)
        check("获取天和的p3工单", dict(customer="天和", priority=4), None)
        check("获取天和的工单", dict(customer="蓝天"), None)
        fields = dict(customer="青山", status="open", limit=7)
        check("请查询'青山'公司所有未解决的工单，最多7个。", fields, 0)
        check("请查询所有未解决的工单，最多7个。", fields, None)
        check("请查询'青山'公司所有未解决的工单，最多5个。", fields, None)

    def test_catalog_requires_unqualified_filter(self):
        def check(q, expected):
            self.check(example(q, {"type": "postgres"}, "Which environment?",
                               description="Retrieve a list of servers"), expected)
        check("List all PostgreSQL servers", 0)
        check("List all PostgreSQL servers in production", None)
        check("List all SQL servers", None)

    def test_task_and_ambiguous_requests(self):
        args = dict(type="add", content="walk")
        q = "Create a to-do at 4pm"
        ask = "What task should I record?"
        self.check(example(q, args, ask), 1)
        self.check(example("Create a to-do to jog at 4pm", args, ask), None)
        row = example(q, args, ask)
        row[1][-1] = "Could you specify the content?"
        self.check(row, None)
        row = example(q, args, ask)
        row[2].append(row[2][0])
        self.check(row, None)

    def test_required_time_and_route(self):
        args = dict(city="Nice", pickup_time="13:00")
        ask = "What pickup time would you prefer?"
        q = "Find rental cars starting May 6 in Nice"
        self.check(example(q, args, ask), 1)
        self.check(example(q + " at noon", args, ask), None)
        args = dict(_from="Nice", to="Lyon")
        ask = "What is the destination?"
        self.check(example("Find trains from Nice", args, ask), 1)
        self.check(example("Find trains from Nice to Nantes", args, ask), None)


if __name__ == "__main__":
    unittest.main()
