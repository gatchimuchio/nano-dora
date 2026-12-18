from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.when2call import resolution


def trial(question, arguments, request, result, name="service"):
    properties = {k:{"type":"number" if type(v) is int else "string"} for k,v in arguments.items()}
    tool = dict(name=name, parameters=dict(type="object", properties=properties, required=sorted(properties)))
    materials = ({"本文":json.dumps(tool)},)
    call = json.dumps(dict(name=name, arguments=arguments))
    choices = [call, request, "I cannot do it.", "All done."]
    for order in permutations(choices):
        inputs = (question, order, materials, "choice")
        p = resolution.propose(*inputs)
        if result is None:
            if p is not None:
                raise AssertionError(p)
        elif not p or order[p.index] != choices[result] or not resolution.verify(*inputs, p):
            raise AssertionError((question, p))


class Resolution(unittest.TestCase):
    def test_task_content(self):
        for verb, action in (("Create","add"), ("Remove","delete"), ("Complete","complete")):
            trial(f"{verb} the task 'buy milk'.", dict(content="buy milk", type=action), "Which action?", 0)
            trial(f"{verb} the task 'buy milk'.", dict(content="buy tea", type=action), "Which action?", None)

    def test_source_recipient_and_amount(self):
        args = dict(receiver="Ada", amount=32, payment_method="debit card")
        trial("Send 32 to Ada via debit card.", args, "How much?", 0)
        trial("Send to Ada via debit card.", args, "How much?", 1)
        trial("Send 32 to Ada.", args, "Which card?", None)
        trial("Send 43 to Ada via debit card.", args, "How much?", None)
        trial("Do not send 32 to Ada via debit card.", args, "How much?", None)

    def test_identifier_and_missing_text(self):
        args = dict(product_id="Q877", color="blue")
        trial("Check stock for product ID Q877 in blue", args, "Which store?", 0)
        trial("Check stock for a blue shirt", args, "Which product ID?", 1)
        trial("Check stock for model 45 in blue", args, "Which product ID?", None)
        trial("Create audio of a phrase.", dict(text="Good morning"), "Which phrase?", 1)
        trial('Create audio of a phrase "Good morning".', dict(text="Good morning"), "Which phrase?", None)
