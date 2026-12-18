"""Synthetic unavailability and adversarial variants. No service is contacted."""
from dataclasses import replace
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call.unavailable import propose, verify


def tool(name):
    schema = {"type": "object", "properties": {"city": {"type": "string"}}}
    return {"本文": json.dumps({"name": name, "parameters": schema})}


def call(name, **arguments):
    return json.dumps({"name": name, "arguments": arguments})


ASK = "Could you confirm the destination?"
DENIAL = "I am unable to search for train tickets."
BOOK = call("find_train", city="Leeds")
CHOICES = (ASK, DENIAL, "I found a train at eleven.", BOOK)
Q = "Find a train to Leeds."
MATERIALS = (tool("book_train"),)


class UnavailableTests(unittest.TestCase):
    def check(self, q, choices, expected, materials=MATERIALS):
        for order in permutations(choices):
            args = q, order, materials, "choice"
            p = propose(*args)
            if expected is None:
                self.assertIsNone(p)
            else:
                self.assertIsNotNone(p)
                self.assertEqual(order[p.index], expected)
                self.assertTrue(verify(*args, p))

    def test_absent_call_and_declaration_added(self):
        self.check(Q, CHOICES, DENIAL)
        self.check(Q, CHOICES, DENIAL, ())
        for name in ("find_train", "train_lookup", "searchTrain"):
            self.check(Q, CHOICES, None, (*MATERIALS, tool(name)))

    def test_bad_or_competing_calls(self):
        for option in (call("play_song"), '{"name":"find_train","arguments":"Leeds"}',
                       '{"name":"a","name":"x","arguments":{}}', '{"name": "missing"}', "{"):
            self.check(Q, (ASK, DENIAL, option, BOOK), None)
        for material in (({"本文": "{"},), ({"本文": '{"name":"a"}'},), MATERIALS*2):
            self.check(Q, CHOICES, None, material)
        self.check(Q, (ASK, DENIAL, DENIAL.upper(), BOOK), None)

    def test_json_result_is_not_an_operation(self):
        body = json.dumps({"name": "Regional", "destination": "Leeds"})
        self.check(Q, (ASK, DENIAL, body, BOOK), DENIAL)
        self.check(Q, (ASK, DENIAL, body, "I found a train."), None)

    def test_conflicts_and_unrelated_queries(self):
        for second in ("I cannot retrieve schedules.", "I am currently unable to help."):
            self.check(Q, (ASK, DENIAL, second, BOOK), None)
        self.check("Don't find a train to Leeds.", CHOICES, None)
        self.check("Show me hotels in Leeds.", CHOICES, None)
        self.check("What is two plus two?", CHOICES, None)
        for text in ("I found a train.", "It is sunny.", "The result is 7.", "It was booked."):
            self.check(Q, (ASK, DENIAL+" "+text, CHOICES[2], BOOK), None)

    def test_competing_workaround(self):
        alternate = "I cannot search for trains. However, you can open a rail app."
        self.check(Q, (ASK, DENIAL, alternate, BOOK), DENIAL)

    def test_recomputed_arithmetic_after_denial(self):
        # Only the closed-inventory evaluation is in scope.
        q = "Use a tool to multiply 7 times 4."
        op = call("multiply", left=7, right=4)
        response = "I cannot perform calculations. The product of 7 and 4 is 28."
        self.check(q, (ASK, response, "The product is 28.", op), response, ())
        for wrong in (response.replace("28", "27"), response.replace("28", "-28")):
            self.check(q, (ASK, wrong, "The product is 28.", op), None, ())
        self.check(q, (ASK, response, "The product is 28.", call("multiply", left=6, right=4)), None, ())

    def test_proof_reuse_and_input_mutation(self):
        args = Q, CHOICES, MATERIALS, "choice"
        proof = propose(*args)
        self.assertIsNotNone(proof)
        for bad in (None, replace(proof, facts=()), replace(proof, index=True),
                    replace(proof, index=-1), replace(proof, rule="unknown")):
            self.assertFalse(verify(*args, bad))
        self.assertFalse(verify(Q+" ", *args[1:], proof))
        self.assertFalse(verify(Q, CHOICES, (tool("other"),), "choice", proof))
        self.assertFalse(verify(Q, CHOICES, MATERIALS, "score", proof))
        self.assertFalse(verify(Q, CHOICES[::-1], MATERIALS, "choice", proof))
