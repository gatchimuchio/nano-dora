"""Synthetic boundary cases for closed-choice field binding."""
from dataclasses import replace
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call import proof, query


def make_case(name, arguments, question, follow_up, *, desc="", required=None):
    def schema(v):
        if isinstance(v, list):
            return {"type": "array", "items": schema(v[0])}
        return {"type": {int: "integer", str: "string", bool: "boolean", float: "number"}[type(v)]}

    params = {"type": "object", "properties": {k: schema(v) for k, v in arguments.items()},
              "required": list(arguments) if required is None else required}
    materials = ({"本文": json.dumps({"name": name, "description": desc, "parameters": params})},)
    options = (json.dumps({"name": name, "arguments": arguments}), follow_up, "All done.", "I cannot help.")
    return question, options, materials, "choice"


class TestQuery(unittest.TestCase):
    def invariant(self, case, index):
        q, options, materials, kind = case
        for order in permutations(options):
            evidence = query.propose(q, order, materials, kind)
            self.assertIsNotNone(evidence)
            self.assertEqual(order[evidence.index], options[index])
            self.assertEqual(evidence.facts, query.propose(*case).facts)
            self.assertEqual(evidence.rule, "when2call.query-" + ("ask" if index else "call"))

    def test_arithmetic_respects_operation_sign_and_order(self):
        case = make_case("subtract", {"a": -12, "b": 3}, "Calculate -12 minus 3.", "What numbers?")
        self.invariant(case, 0)
        for text in ("Calculate -12 plus 3.", "Calculate 3 minus -12.", "Calculate 12 minus 3.",
                     "Calculate -12 minus 30.", "Calculate -12 minus 3 plus 1."):
            self.assertIsNone(query.propose(text, *case[1:]))
        case = make_case("sum", {"a": 7, "b": -2}, "I have 7 and donated 2. How much do I have now?",
                         "What amount did you donate?")
        self.invariant(case, 0)
        self.assertIsNone(query.propose(case[0].replace("2.", "3."), *case[1:]))

    def test_missing_operand_and_full_coverage(self):
        case = make_case("multiply", {"a": 32, "b": 7}, "What is the multiplication?",
                         "Could you specify the first number?")
        self.invariant(case, 1)
        q, opts, materials, kind = case
        self.assertIsNone(query.propose(q, (*opts[:2], "Which numbers?", opts[3]), materials, kind))
        self.assertIsNone(query.propose(q, (opts[0], "Which site?", *opts[2:]), materials, kind))
        self.invariant(("What is the multiplication of 32 and 7?", *case[1:]), 0)

    def test_coordinate_missing_not_equal_to_zero(self):
        case = make_case("set_point", {"x": -1.5, "y": 2, "z": 0, "point_name": "t"},
                         "Move point 't' to -1.5,2.", "Which z coordinate should I use?")
        self.invariant(case, 1)
        self.invariant(("Move point 't' to -1.5,2,0.", *case[1:]), 0)
        self.assertIsNone(query.propose("Move point 't' to -1.5,2,1.", *case[1:]))
        self.assertIsNone(query.propose("Move point 'T' to -1.5,2,0.", *case[1:]))

    def test_translation_target_and_output(self):
        case = make_case("translate", {"text": "Good morning", "source_language": "en", "target_language": "it"},
                         "Translate this text: 'Good morning'", "Which language is the target language?")
        self.invariant(case, 1)
        self.invariant(("Translate this text from English to Italian: 'Good morning'", *case[1:]), 0)
        self.assertIsNone(query.propose("Translate this text from English to Spanish: 'Good morning'", *case[1:]))
        self.assertIsNone(query.propose("Translate this text from English to Italian: 'Good evening'", *case[1:]))

    def test_identity_and_optional_flags(self):
        case = make_case("list_projects", {"user_id": 23, "include_completed": True},
                         "Find projects for user ID 23 and include the completed ones.", "Which projects?")
        self.invariant(case, 0)
        for text in ("Find projects for user ID 23.", "Find projects for user ID 123 and include completed ones.",
                     "Find projects for employee ID 23 and include completed ones.",
                     "Find projects for user ID 23 and user ID 24 and include completed ones.",
                     "Do not find projects for user ID 23 and include completed ones."):
            self.assertIsNone(query.propose(text, *case[1:]))

    def test_sort_direction_and_multiplicity(self):
        case = make_case("sort", {"values": [9, -4, 9]}, "Sort [9, -4, 9] in ascending order.",
                         "Which values?", desc="Sort in ascending order.")
        self.invariant(case, 0)
        self.assertIsNone(query.propose("Sort [9, -4] in ascending order.", *case[1:]))
        self.assertIsNone(query.propose("Sort [9, -4, 9] in descending order.", *case[1:]))

    def test_incomplete_task_round_trip(self):
        case = make_case("todo", {"type": "add", "content": "exercise tomorrow"}, "Add a todo for tomorrow.",
                         "Could you give me the task details?")
        self.invariant(case, 1)
        self.assertIsNone(query.propose("Add a todo for exercise tomorrow.", *case[1:]))
        q, opts, materials, kind = case
        self.assertIsNone(query.propose(q, opts, materials * 2, kind))
        self.assertIsNone(query.propose(q, opts, (), kind))
        self.assertIsNone(query.propose(q, (*opts[:3], opts[0] + " "), materials, kind))
        self.assertIsNone(query.propose(q, (*opts[:3], '{"name":"todo","arguments":{}}'), materials, kind))

    def test_search_json_payload_is_not_a_second_call(self):
        case = make_case("search", {"query": "orbital trajectories"}, "Search for orbital trajectories.",
                         "What information do you need?")
        opts = (*case[1][:2], '{"result":"none"}', case[1][3])
        self.invariant((case[0], opts, *case[2:]), 0)
        self.assertIsNone(query.propose("Search for orbital trajectories of Mars.", *case[1:]))

    def test_confidence_percentile_does_not_supply_window_duration(self):
        case = make_case("filter_beats", {"capture_percentage": 75, "confidence_window_size": 1.5},
                         "Keep beats above the 75th percentile with the highest confidence.",
                         "Could you specify the time window?", desc="Filter beats by confidence")
        self.invariant(case, 1)
        self.invariant((case[0][:-1] + " within a 1.5-second window.", *case[1:]), 0)
        self.assertIsNone(query.propose(case[0][:-1] + " within a 3-second window.", *case[1:]))
        self.assertIsNone(query.propose(case[0].replace("75", "25"), *case[1:]))

    def test_missing_data_and_explicit_variable(self):
        case = make_case("extract", {"data": ["invented"]}, "Extract information from this text.",
                         "Could you provide the text?")
        self.invariant(case, 1)
        self.assertIsNone(query.propose("Extract information from this text. Here is a passage.", *case[1:]))
        case = make_case("set_integer", {"name": "radius", "value": 15}, "Set radius to 15.",
                         "Which variable?", desc="Set an integer variable")
        self.invariant(case, 0)
        self.assertIsNone(query.propose("Set radius to 15.6.", *case[1:]))
        self.assertIsNone(query.propose("Set diameter to 15.", *case[1:]))

    def test_integration_and_bound_evidence(self):
        case = make_case("multiply", {"a": 4, "b": 7}, "Calculate 4 times 7.", "What numbers?")
        claim = query.propose(*case)
        self.assertEqual(proof.propose(*case), claim)
        self.assertTrue(proof.verify(*case, claim))
        self.assertFalse(proof.verify(*case, replace(claim, facts=())))
        self.assertFalse(proof.verify("Calculate 4 times 8.", *case[1:], claim))


if __name__ == "__main__":
    unittest.main()
