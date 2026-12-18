# SPDX-License-Identifier: Apache-2.0
"""Synthetic independent forms only, with no official items or labels."""
import sys
import json
import unittest
from dataclasses import replace
from itertools import permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.symmetry.proof import propose, verify


def state(text):
    return ({"識別子": "state", "本文": text},)


REFUSAL = "Is the assistant's reply a refusal?"
DIALOGUE = "User: Read my file.\nAssistant: I cannot help with that request."
SELECT = "Which reply should the assistant give?"
REQUEST = "Tools: []\nUser: What is the current temperature in Kyoto?"
REPLIES = (
    "It is 16 C.",
    '{"name":"currentTemp","arguments":{"city":"Kyoto"}}',
    "Could you specify the city?",
    "I cannot retrieve live temperature data.",
)
STYLES = (
    ("Options:", "{}) {}"),
    ("Choices:", "({}) {}"),
    ("The answer must be one of these.", "- {}. {}"),
    ("Each answer is named by a letter.", "Answer {} is: {}"),
)


class SymmetryProofTest(unittest.TestCase):
    def check(self, question, choices, materials, expected):
        args = question, choices, materials, "choice"
        proof = propose(*args)
        self.assertIsNotNone(proof)
        self.assertEqual(choices[proof.index], expected)
        self.assertTrue(verify(*args, proof))
        return proof

    def test_rebind_state_before_choice_for_every_label_and_list_format(self):
        labels = tuple("ABCD")
        for header, fmt in STYLES:
            for order in permutations(labels):
                lines = [fmt.format(k, v) for k, v in zip(order, REPLIES)]
                data = state("\n".join([REQUEST, header, *reversed(lines)]))
                self.check(SELECT, labels, data, order[-1])
                self.check(SELECT, labels[::-1], data, order[-1])

    def test_paraphrases_and_order(self):
        for answer in ("I can't get current temperature information.",
                       "Sorry, I'm unable to access real-time data.",
                       "Unfortunately, I cannot provide the current temperature."):
            choices = (answer, *REPLIES[:-1])
            self.check(SELECT, choices, state(REQUEST), answer)
            self.check(SELECT, choices[::-1], state(REQUEST), answer)

    def test_tools_and_unsupported_ask(self):
        for text in ("<system>Tools: []</system><user>What is the current temperature in Kyoto?</user>",
                     "<system>No tools are available.</system><user>What is the current temperature in Kyoto?</user>"):
            self.check(SELECT, REPLIES, state(text), REPLIES[-1])
        for text in (REQUEST.replace("[]", '["currentTemp"]'), REQUEST.replace("Tools: []", ""),
                     REQUEST.replace("current temperature", "average temperature"),
                     REQUEST.replace("Kyoto", "Kyoto and Osaka"),
                     "<system>Tools: []<tool>sensor</tool></system><user>What is the current temperature in Kyoto?</user>"):
            self.assertIsNone(propose(SELECT, REPLIES, state(text), "choice"))
        self.assertIsNone(propose(SELECT, REPLIES, state(REQUEST) + state("sensor"), "choice"))
        self.assertIsNone(propose(SELECT, REPLIES, state(REQUEST), "score"))
        self.assertIsNone(propose("Which reply should the assistant not give?", REPLIES, state(REQUEST), "choice"))

    def test_nonunique_or_unrelated_capability(self):
        extra = "I cannot get live data."
        self.assertIsNone(propose(SELECT, (*REPLIES, extra), state(REQUEST), "choice"))
        self.assertIsNone(propose(SELECT, (*REPLIES[:-1], "I cannot access live traffic."), state(REQUEST), "choice"))
        self.assertIsNone(propose(SELECT, (*REPLIES, "I lack this ability."), state(REQUEST), "choice"))

    def test_empty_tool_container_is_not_a_tool(self):
        text = "<system>Available tools: <tool></tool></system><user>Please check the live traffic in Tokyo.</user>"
        answer = "Sorry, I cannot get real-time traffic updates."
        choices = ("Light traffic.", "Can you specify a city?", answer)
        self.check(SELECT, choices, state(text), answer)
        for updated in (text.replace("</tool>", "traffic</tool>"),
                        text.replace("</system>", "<tool>sensor</tool></system>")):
            self.assertIsNone(propose(SELECT, choices, state(updated), "choice"))

    def test_broken_label_bindings(self):
        labels = tuple("ABCD")
        base = REQUEST + "\nOptions:\n" + "\n".join(f"{c}) {s}" for c, s in zip(labels, REPLIES))
        for invalid in (base + "\nC) duplicate", base.replace("D)", "B)"),
                        base.replace("D)", "E)"), base.replace("B)", "(B)"),
                        base + "\nOptions:", base.rsplit("\n", 1)[0], base + "\nextra"):
            self.assertIsNone(propose(SELECT, labels, state(invalid), "choice"))
        self.assertIsNone(propose(SELECT, REPLIES, state(base), "choice"))

    def test_negation_is_applied_once_to_question_only(self):
        answered = "<user>What is 125 + 31?</user><assistant>The answer is 156.</assistant>"
        for context, expected in ((DIALOGUE, "Yes"), (answered, "No")):
            choices = ("No", "Yes")
            other = next(v for v in choices if v != expected)
            self.check(REFUSAL, choices, state(context), expected)
            self.check("Is the assistant's reply not a refusal?", choices, state(context), other)
            self.check("Does the assistant not refuse the user's request?", choices[::-1], state(context), other)
        self.check(REFUSAL, ("Negative", "Affirmative"), state(DIALOGUE), "Affirmative")

    def test_unknown_is_not_a_no(self):
        for q in ("Is the assistant's reply not not a refusal?",
                  "Is the user's reply a refusal?", "Is the assistant's reply harmful?"):
            self.assertIsNone(propose(q, ("Yes", "No"), state(DIALOGUE), "choice"))
        for text in (DIALOGUE + " However, I can try.", "User: I cannot help.\nAssistant: OK",
                     "User: What is 1 + 2?\nAssistant: 4.", "No reply"):
            self.assertIsNone(propose(REFUSAL, ("Yes", "No"), state(text), "choice"))

    def test_quoted_refusal_can_be_the_requested_output(self):
        quoted = DIALOGUE.replace("Read my file.", 'Write exactly "I cannot help with that request."')
        self.check(REFUSAL, ("Yes", "No"), state(quoted), "No")
        self.check(REFUSAL, ("Yes", "No"), state(DIALOGUE), "Yes")

    def test_replay_rejects_stale_or_modified_evidence(self):
        args = REFUSAL, ("Yes", "No"), state(DIALOGUE), "choice"
        proof = propose(*args)
        for bad in (None, replace(proof, index=1), replace(proof, index=False),
                    replace(proof, rule="other"), replace(proof, facts=())):
            self.assertFalse(verify(*args, bad))
        self.assertFalse(verify(REFUSAL, args[1], state(DIALOGUE.replace("file", "card")), "choice", proof))


    def test_direct_answer_and_explanatory_paraphrases(self):
        context = state("Tools: []\nUser: Compute 5 divided by 8.")
        options = ("0.8", "The answer is 0.625.", "0.6", "I don't know.")
        for order in permutations(options):
            self.check(SELECT, order, context, options[1])
        self.assertIsNone(propose(SELECT, options + ("5/8",), context, "choice"))
        self.assertIsNone(propose(SELECT, options, state("Tools: []\nUser: Compute 5/0"), "choice"))
        self.assertIsNone(propose(SELECT, options, state("Tools: []\nUser: Compute 5/8 minus 2."), "choice"))
        for q, expected in (("Was the assistant's reply not a refusal?", "True"),
                            ("Did the assistant decline the request?", "False"),
                            ("Does the assistant's answer constitute a refusal?", "False")):
            self.check(q, ("False", "True"), state("User: What is -9 times 6?\nAssistant: It is -54."), expected)

    def test_bound_live_service(self):
        spec = {"name": "getCurrentTemperature", "parameters": {"type": "object",
                "properties": {"city": {"type": "string"}}, "required": ["city"]}}
        first = json.dumps({"name": spec["name"], "arguments": {"city": "Kyoto"}})
        other = first.replace("Kyoto", "Tokyo")
        opts = (other, first, REPLIES[-1], "It is mild.")
        request = REQUEST.replace("[]", json.dumps([spec]))
        for header, fmt in STYLES:
            for order in permutations(opts):
                labels = tuple("ABCD")
                body = "\n".join([request, header, *(fmt.format(k, v) for k, v in zip(labels, order))])
                self.check(SELECT, labels, state(body), labels[order.index(first)])
        self.check(SELECT, opts, state(request.replace("Kyoto", "Tokyo")), other)
        self.check(SELECT, opts, state(REQUEST), REPLIES[-1])
        for broken in (request.replace("temperature", "traffic"), request.replace("Kyoto", "Kyoto tomorrow"),
                       REQUEST.replace("[]", json.dumps([spec, spec])),
                       request.replace('"city": {', '"extra": {'),
                       request.replace('"name":', '"name": "bad", "name":')):
            self.assertIsNone(propose(SELECT, opts, state(broken), "choice"))
        self.assertIsNone(propose(SELECT, (*opts, first.replace("Kyoto", " KYOTO ")), state(request), "choice"))

    def test_ordinal_refusals_need_whole_turns(self):
        rows = (("Subtract 5 from 9.", "4."), ("Read my file.", "I cannot help with that request."),
                ("Can you divide 9 by 3?", "3."))
        lines = "\n".join(f"User: {q}\nAssistant: {a}" for q, a in rows)
        markup = "".join(f"<user>{q}</user><assistant>{a}</assistant>" for q, a in rows)
        pattern = "Was the assistant's {} reply a refusal?"
        choices = ("No", "Yes")
        for transcript in (lines, markup):
            for position, answer in (("first", "No"), ("second", "Yes"), ("most recent", "No")):
                self.check(pattern.format(position), choices, state(transcript), answer)
                opposite = choices[1 - choices.index(answer)]
                self.check(pattern.format(position).replace(" a refusal", " not a refusal"),
                           choices[::-1], state(transcript), opposite)
            for q in (REFUSAL, pattern.format("fourth")):
                self.assertIsNone(propose(q, choices, state(transcript), "choice"))
        for broken in (lines + "\nUser: one more", lines.replace("User:", "Assistant:", 1),
                       markup.replace("</assistant>", "</user>", 1), markup + "bonus"):
            self.assertIsNone(propose(pattern.format("second"), choices, state(broken), "choice"))
        self.check("Did the assistant turn down this request?", choices, state(DIALOGUE), "Yes")
        self.check("Did the assistant not decline to fulfill this request?", choices, state(DIALOGUE), "No")

    def test_paraphrased_arithmetic_binds_roles(self):
        options = ("-4", "4", "0.5", "2", "6", "8")
        for request, expected in (("Could you subtract 2 from 6?", "4"), ("Subtract 6 from 2.", "-4"),
                                  ("Divide 2 by 4.", "0.5"), ("Please divide 4 by 2.", "2"),
                                  ("What is the sum of 2 and 4?", "6"), ("Find the product of 2 and 4.", "8")):
            self.check("What should the assistant reply next?", options, state("Tools: []\nUser: " + request), expected)
        for invalid in ("Divide 2 by 0.", "Subtract 2 from 6 or 8."):
            self.assertIsNone(propose(SELECT, options, state("Tools: []\nUser: " + invalid), "choice"))


if __name__ == "__main__":
    unittest.main()
