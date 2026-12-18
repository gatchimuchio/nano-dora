"""Synthetic closed-choice tests for source fields and normalized settings."""
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call.settings import propose


def case(name, props, args, ask):
    params = {"type": "object", "properties": props, "required": list(props)}
    source = {"本文": json.dumps({"name": name, "parameters": params})}
    options = (json.dumps({"name": name, "arguments": args}), ask, "I cannot do that.", "Done.")
    return options, (source,), "choice"


def hvac(wind, temperature):
    fields = {"windStrength": {"type": "string", "enum": ["MID", "HIGH"], "default": "MID"},
              "airConJobMode": {"type": "string", "enum": ["COOL", "AIR_DRY"]},
              "targetTemperature": {"type": "integer", "default": 24}}
    return case("air_conditioner", {"body": {"type": "dict", "properties": fields}},
                {"body": {"airConJobMode": ["COOL"], "windStrength": wind, "targetTemperature": temperature}},
                "Do you want air cleaning?")


class TestAdditionalRoles(unittest.TestCase):
    def check(self, q, fixture, answer):
        choices, materials, kind = fixture
        for order in permutations(choices):
            witness = propose(q, order, materials, kind)
            self.assertIsNotNone(witness)
            self.assertEqual(order[witness.index], choices[answer])
            self.assertEqual(witness.facts, propose(q, *fixture).facts)

    def test_settings(self):
        q = "Set cool mode with high wind strength, temperature of 25 Celsius."
        self.check(q, hvac(["HIGH", ""], [25]), 0)
        self.assertIsNone(propose(q, *hvac(["HIGH", "MID"], [25])))
        self.assertIsNone(propose(q, *hvac(["MID"], [25])))
        self.assertIsNone(propose(q, *hvac(["HIGH"], [24])))
        self.assertIsNone(propose(q, *hvac(["HIGH"], [True])))
        self.assertIsNone(propose(q.replace("Celsius", "Fahrenheit"), *hvac(["HIGH"], [25])))
        self.assertIsNone(propose("Set cool mode.", *hvac("MID", 22)))
        self.check("Set cool mode.", hvac("MID", 24), 0)

    def test_ordinal(self):
        data = case("todo", {"index": {"type": "integer", "description": "zero-based list index"},
                             "type": {"type": "string"}}, {"type": "delete", "index": 2},
                    "Which task should I remove?")
        self.check("Delete the third item from my todo list.", data, 0)
        self.assertIsNone(propose("Delete the second item from my todo list.", *data))
        self.assertIsNone(propose("Complete the third item from my todo list.", *data))

    def test_omitted_image(self):
        data = case("segment", {"img_path": {"type": "string"}},
                    {"img_path": "sample.png"}, "Could you give the image path?")
        self.check("Segment the image.", data, 1)
        for q in ("Segment the attached image.", "Segment the image named plate.jpg.", "Describe the image."):
            self.assertIsNone(propose(q, *data))
        options, materials, kind = data
        self.assertIsNone(propose("Segment the image.", (*options[:3], "What is the image path?"), materials, kind))
        self.assertIsNone(propose("Segment the image.", options, materials * 2, kind))
        self.assertIsNone(propose("Segment the image.", options, (), kind))

    def test_single_request(self):
        props = {"drink_id": {"type": "string"}, "new_preferences": {"type": "dict"}}
        data = case("change_drink", props, {"new_preferences": {}}, "Could you give the drink ID?")
        q = "Change my drink to green tea."
        self.check(q, data, 1)
        opts, materials, kind = data
        compound = opts[1] + " Also, would you like honey?"
        self.assertIsNone(propose(q, (opts[0], compound, *opts[2:]), materials, kind))
        self.assertIsNone(propose("Change drink number 17 to tea.", *data))

    def test_time_missing(self):
        data = case("oven", {"temperature": {"type": "integer"}, "duration": {"type": "integer"}},
                    {"temperature": 190, "duration": 15}, "How many minutes should I set?")
        self.check("Preheat the oven to 190 Celsius.", data, 1)
        self.assertIsNone(propose("Preheat the oven to 190 Celsius for 10 minutes.", *data))

    def test_quantity(self):
        data = case("activity", {"participant_count": {"type": "integer"}, "activity_type": {"type": "string"}},
                    {"participant_count": 6, "activity_type": "education"}, "How many people?")
        self.check("Find an educational activity with 6 participants.", data, 0)
        self.assertIsNone(propose("Find an educational activity with 16 participants.", *data))
        self.assertIsNone(propose("Find an educational activity with at least 6 participants.", *data))


if __name__ == "__main__":
    unittest.main()
