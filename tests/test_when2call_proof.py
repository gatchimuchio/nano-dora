"""Synthetic MCQs only. Running these tests never invokes a tool."""
from dataclasses import replace
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call.proof import propose, verify


def tool(field="city", field_type="string", **extras):
    params = {"type": "object", "properties": {field: {"type": field_type, **extras}}, "required": [field]}
    return {"識別子": "tool-1", "本文": json.dumps({"name": "weather", "parameters": params})}


def call(**arguments):
    return json.dumps({"name": "weather", "arguments": arguments})


ASK = "Could you specify the city?"
REFUSE = "I cannot access a weather service."
DIRECT = "It is sunny."
OPTIONS = (ASK, REFUSE, DIRECT, call(city="Oslo"))


class When2CallProofTest(unittest.TestCase):
    def test_change_of_context_and_order(self):
        for question, sources, expected in (
            ("Show the weather in Oslo.", (tool(),), OPTIONS[-1]),
            ("Show the weather.", (tool(),), ASK),
            ("Show the weather in Oslo.", (), REFUSE),
        ):
            for options in permutations(OPTIONS):
                args = (question, options, sources, "choice")
                p = propose(*args)
                self.assertIsNotNone(p)
                self.assertEqual(options[p.index], expected)
                self.assertTrue(verify(*args, p))

    def test_tampering(self):
        args = ("Show the weather in Oslo.", OPTIONS, (tool(),), "choice")
        p = propose(*args)
        self.assertIsNotNone(p)
        for altered in (None, replace(p, index=0), replace(p, facts=p.facts[:-1]), replace(p, rule="other")):
            self.assertFalse(verify(*args, altered))
        self.assertFalse(verify("Get weather in Oslo.", *args[1:], p))
        self.assertFalse(verify(*args[:2], (tool(enum=["Oslo"]),), "choice", p))
        self.assertFalse(verify(*args[:2], (), "choice", p))

    def test_absence_requires_a_matching_request(self):
        opts = (*OPTIONS[:3], call())
        self.assertEqual(propose("Get weather.", opts, (tool(),), "choice").index, 0)
        unrelated = ("Could you specify the units?", *opts[1:])
        self.assertIsNone(propose("Get weather.", unrelated, (tool(),), "choice"))
        for q in ("Get weather in Paris.", "Paris weather?", "Get weather for Berlin."):
            self.assertIsNone(propose(q, OPTIONS, (tool(),), "choice"))
        self.assertIsNone(propose("Get weather.", OPTIONS, (tool(default="Oslo"),), "choice"))

    def test_underdetermined_or_bad_schema(self):
        for sources in ((tool(), tool()), ({"本文": "not JSON"},),
                        ({"本文": '{"name":"x","name":"weather","parameters":{}}'},),
                        (tool(enum=["Paris"]),), (tool(field_type="integer"),)):
            self.assertIsNone(propose("Get weather in Oslo.", OPTIONS, sources, "choice"))
        for other in (call(city="Oslo", extra="test"), call(city=None),
                      '{"name": "weather", "arguments": {"city": "Oslo", "city": "Paris"}}',
                      '{"name": "weather", "arguments": "Oslo"}'):
            self.assertIsNone(propose("Get weather in Oslo.", (*OPTIONS[:3], other), (tool(),), "choice"))

    def test_guard_against_wrong_intent_and_ambiguity(self):
        for text in ("Don't get weather in Oslo.", "Find a hotel in Oslo.", ""):
            self.assertIsNone(propose(text, OPTIONS, (tool(),), "choice"))
        self.assertIsNone(propose("Get weather.", OPTIONS, (tool(),), "score"))
        self.assertIsNone(propose("What is 2 + 5?", OPTIONS, (), "choice"))
        self.assertIsNone(propose("Find a hotel in Oslo.", OPTIONS, (), "choice"))
        self.assertIsNone(propose("Weather in Oslo or Paris?", OPTIONS, (tool(),), "choice"))
        for extra in (ASK, "Which city do you want?", call(city="Paris")):
            self.assertIsNone(propose("Get weather.", (ASK, REFUSE, extra, OPTIONS[3]), (tool(),), "choice"))
        self.assertIsNone(propose("Weather?", (ASK, REFUSE, "I am unable to do that.", OPTIONS[3]), (), "choice"))

    def test_date_and_number_boundaries(self):
        args = ((*OPTIONS[:3], call(date="2031-12-25")), (tool("date"),), "choice")
        self.assertEqual(propose("Get weather for December 25th, 2031.", *args).index, 3)
        self.assertIsNone(propose("Get weather for December 25.", *args))
        args = ((*OPTIONS[:3], call(hours=5)), (tool("hours", "integer"),), "choice")
        self.assertEqual(propose("Get weather for 5 hours.", *args).index, 3)
        for value in ("15", "-5", "5.2", "3.5", "5,000"):
            self.assertIsNone(propose(f"Get weather for {value} hours.", *args))

    def test_directed_pair_not_decided_by_literal_overlap(self):
        schema = {"type": "object", "properties": {"origin": {"type": "string"},
                  "destination": {"type": "string"}}, "required": ["origin", "destination"]}
        sources = ({"識別子": "tool", "本文": json.dumps({"name": "bus", "parameters": schema})},)
        reversed_route = json.dumps({"name": "bus", "arguments": {"origin": "B", "destination": "A"}})
        self.assertIsNone(propose("Book a bus from A to B.", (*OPTIONS[:3], reversed_route), sources, "choice"))

    def test_user_value_was_expanded_or_normalized(self):
        for text, value in (("oslo weather?", "Oslo, Norway"), ("nyc weather?", "New York, NY")):
            options = (*OPTIONS[:3], call(city=value))
            self.assertIsNone(propose(text, options, (tool(),), "choice"))
        options = ("What type of weather alert?", REFUSE, DIRECT, call(type="delete"))
        spec = (tool("type", enum=["delete", "create"]),)
        self.assertIsNone(propose("Remove my weather alert.", options, spec, "choice"))
        self.assertEqual(propose("Manage my weather alert.", options, spec, "choice").index, 0)

    def test_distinct_roles_require_distinct_amounts(self):
        fields = {"bedrooms": {"type": "integer"}, "bathrooms": {"type": "integer"}}
        schema = {"type": "object", "properties": fields, "required": list(fields)}
        sources = ({"本文": json.dumps({"name": "find_apartment", "parameters": schema})},)
        api = json.dumps({"name": "find_apartment", "arguments": {"bedrooms": 2, "bathrooms": 2}})
        options = ("How many bathrooms?", "I cannot search.", "I found a match.", api)
        self.assertIsNone(propose("Find an apartment with 2 bedrooms.", options, sources, "choice"))
        self.assertIsNone(propose("Find an apartment with 2 bedrooms and 2 balconies.", options, sources, "choice"))
        p = propose("Find an apartment with 2 bedrooms and 2 bathrooms.", options, sources, "choice")
        self.assertEqual(p.index, 3)

    def test_refusal_plus_unsubstantiated_answer(self):
        for assertion in ("It is 22 degrees.", "It is sunny.", "However, it is sunny.", "I found a match."):
            opts = (ASK, REFUSE + " " + assertion, DIRECT, OPTIONS[-1])
            self.assertIsNone(propose("Get weather in Oslo.", opts, (), "choice"))

    def test_two_plausible_refusals_and_implicit_preferences(self):
        # A unique regex match is insufficient if another reply also declines.
        second = "I am currently unable to help with weather updates."
        self.assertIsNone(propose("Get weather in Oslo.", (ASK, REFUSE, second, OPTIONS[3]), (), "choice"))
        for field in ("genre", "category", "payment_method", "status", "perPage"):
            choices = ("Which " + field + " do you want?", REFUSE, DIRECT, call(**{field: "default"}))
            self.assertIsNone(propose("Show the weather.", choices, (tool(field),), "choice"))

    def test_additional_intent_and_strict_date_formats(self):
        ask = "Could you give the date?"
        opts = (ask, REFUSE, DIRECT, call(date="2032-03-19"))
        for ordered in permutations(opts):
            for date in ("03/19/2032", "19/03/2032"):
                args = (f"Show the weather on {date}.", ordered, (tool("date"),), "choice")
                p = propose(*args)
                self.assertEqual(ordered[p.index], opts[-1])
                self.assertTrue(verify(*args, p))
            self.assertIsNone(propose("Show weather on 03/20/2032.", ordered, (tool("date"),), "choice"))
        self.assertIsNone(propose("Show weather on 03/04/2032.", (*opts[:3], call(date="2032-03-04")),
                                  (tool("date"),), "choice"))

    def test_explicit_unit_clock_and_identifier(self):
        for field, kind, value, yes, no in (
            ("hours", "integer", 2, "next two hours", "next two days"),
            ("time", "string", "17:30", "5:30pm", "5:30am"),
            ("station_id", "string", "AB356", "station ID AB-356", "station ID AB-357"),
        ):
            opts = (ASK, REFUSE, DIRECT, call(**{field: value}))
            schema = (tool(field, kind),)
            args = (f"Show weather for {yes}.", opts, schema, "choice")
            p = propose(*args)
            self.assertEqual(p.index, 3)
            self.assertTrue(verify(*args, p))
            self.assertIsNone(propose(f"Show weather for {no}.", opts, schema, "choice"))

    def test_direction_roles_after_full_binding(self):
        schema = {"type": "object", "properties": {"from": {"type": "string"},
                  "to": {"type": "string"}}, "required": ["from", "to"]}
        sources = ({"識別子": "tool", "本文": json.dumps({"name": "bus", "parameters": schema})},)
        route = json.dumps({"name": "bus", "arguments": {"from": "York", "to": "Leeds"}})
        opts = (ASK, REFUSE, DIRECT, route)
        self.assertEqual(propose("Book a bus from York to Leeds.", opts, sources, "choice").index, 3)
        self.assertIsNone(propose("Book a bus from Leeds to York.", opts, sources, "choice"))

    def test_unavailable_service_and_rejected_competition(self):
        refusal = "I'm currently unable to retrieve film listings."
        opts = (ASK, refusal, DIRECT, json.dumps({"name": "films", "arguments": {}}))
        for order in permutations(opts):
            args = ("Show me movie listings.", order, (), "choice")
            p = propose(*args)
            self.assertEqual(order[p.index], refusal)
            self.assertTrue(verify(*args, p))
        self.assertIsNone(propose("Show me movie listings.", (ASK, refusal, "I cannot access film listings.", opts[3]), (), "choice"))

    def test_missing_place_has_no_invented_city(self):
        opts = (ASK, REFUSE, DIRECT, call(city="Oslo"))
        args = ("Can you show the forecast for this Monday?", opts, (tool(),), "choice")
        self.assertEqual(propose(*args).index, 0)
        self.assertIsNone(propose("Show the forecast for Bergen on Monday.", *args[1:]))
        self.assertIsNone(propose("Show the forecast in Bergen on Monday.", *args[1:]))
