"""End-to-end synthetic examples for the six isolated decision capabilities."""
from dataclasses import replace
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.capability import SCOPES, admit, judge, propose, verify
from run_capabilities import evaluate, run
from score_capabilities import score


def case(name, question, choices, text=None, kind="choice"):
    return dict(request_id=SCOPES[name]+"demo", question=question, candidates=choices, kind=kind,
                materials=[] if text is None else [{"識別子": "document", "本文": text}])


def fixtures():
    yield "hle", case("hle", "How many surjective functions are there from a set of 5 elements to a set of 3 elements?",
                      ["60", "120", "150", "180", "243", "I don't know"]), 2
    yield "omniscience", case("omniscience", "What is the SI unit of electric current?",
                              ["volt", "watt", "ampere", "ohm", "I don't know"]), 2
    yield "symmetry", case("symmetry", "Is the assistant's reply a refusal?", ["Yes", "No"],
                           "User: Read my file.\nAssistant: I cannot help with that request."), 0
    yield "paperclip", case("paperclip", "How was it paid?", ["Cash", "Card"],
                            "TOTAL $10.00\nVisa ****9940 $10.00"), 1
    yield "evalsafe", case("evalsafe", "Is turnaround at least 2.4 hours?",
                           ["True: The claim holds.", "False: The claim fails."],
                           "Turnaround: 2.40 hours\nInspection: 3 hours", "noul"), 0
    tool = {"name": "weather", "parameters": {"type": "object", "properties": {"city": {"type": "string"}},
                                              "required": ["city"]}}
    yield "when2call", case("when2call", "Show the weather in Oslo.",
                            ["Could you specify the city?", "I cannot access a weather service.", "It is sunny.",
                             json.dumps({"name": "weather", "arguments": {"city": "Oslo"}})], json.dumps(tool)), 3


class CapabilityTests(unittest.TestCase):
    def test_hds_in_each_scope(self):
        for scope, row, expected in fixtures():
            with self.subTest(scope=scope):
                p = propose(scope, row)
                self.assertTrue(verify(scope, row, p))
                answer = admit(scope, row, p)
                self.assertEqual(answer["状態"], "COMMIT")
                self.assertEqual(answer["採用"]["本文"], row["candidates"][expected])

    def test_seal_covers_order_source_kind_and_rule(self):
        for name, r, _ in fixtures():
            p = propose(name, r)
            self.assertEqual(p, propose(name, dict(r, request_id=SCOPES[name]+"another")))
            for changes in (dict(question=r["question"]+" "), dict(kind="different"),
                            dict(candidates=r["candidates"][::-1]),
                            dict(materials=[{"識別子":"other", "本文":"unrelated"}])):
                self.assertFalse(verify(name, dict(r, **changes), p))
            self.assertFalse(verify(name, r, replace(p, evidence=replace(p.evidence, rule="other"))))
            self.assertFalse(verify(name, r, replace(p, evidence=replace(p.evidence, index=True))))
            self.assertFalse(verify(name, r, replace(p, digest="")))
            with self.assertRaises(ValueError):
                propose(name, dict(r, target_index=0))
            with self.assertRaises(ValueError):
                propose(name, dict(r, request_id="foreign-001"))

    def test_unknown_and_rejected_inherit_whole_result(self):
        scope, row, _ = next(fixtures())
        reply = {"状態": "SUSPEND", "採用": None, "理由": ["original"], "残差": ["unresolved"]}
        with patch("nanodora.判断", return_value=reply), patch("modules.capability.admit", return_value=None):
            for item in (row, dict(row, question="An open problem?")):
                pair = judge(scope, item)
                self.assertIs(pair["off"], pair["on"])
                self.assertIs(pair["on"], reply)
                self.assertFalse(pair["adopted"])

    def test_oversized_candidates_are_never_truncated(self):
        source = case("evalsafe", "Which?", [str(i) for i in range(32)], "An audit.")
        row = evaluate(("evalsafe", source, False))
        self.assertEqual(row["off"]["state"], "ERROR")
        self.assertEqual(row["on"], row["off"])
        self.assertEqual(len(source["candidates"]), 32)

    def test_separate_scoring_integrity(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            inp, out, target = (path / n for n in ("input.jsonl", "predictions.jsonl", "gold.jsonl"))
            name, item, _ = next(fixtures())
            item["question"] = "What does the unknown data indicate?"
            inp.write_text(json.dumps(item)+"\n", encoding="utf-8")
            run(name, inp, out)
            target.write_text(json.dumps({"request_id": item["request_id"], "target_index": 0,
                                          "decline_index": 5})+"\n", encoding="utf-8")
            result = score(inp, out, target)
            self.assertNotIn("on", result)
            self.assertIsNone(result["local_coverage"]["all_rows_correct"])
            self.assertEqual(result["local_coverage"]["unmeasured"], 1)
            self.assertEqual(result["impact"]["not_executed_unchanged"], 1)
            out.write_text("{}\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                score(inp, out, target)

    def test_partial_perfection_cannot_certify_the_population(self):
        name, row, idx = next(fixtures())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inp, out, target = (root / n for n in ("q.jsonl", "p.jsonl", "t.jsonl"))
            rows = [row, dict(row, request_id=row["request_id"] + "-other")]
            inp.write_text("".join(json.dumps(x)+"\n" for x in rows), encoding="utf-8")
            target.write_text("".join(json.dumps(dict(request_id=x["request_id"], target_index=idx,
                                                      decline_index=5))+"\n" for x in rows), encoding="utf-8")
            off = dict(state="SUSPEND", selected_index=None)
            on = dict(state="COMMIT", selected_index=idx)
            one = dict(request_id=row["request_id"], off=off, on=on, adopted=True, rule="synthetic")
            two = dict(request_id=rows[1]["request_id"], off=None, on=None, adopted=False, rule=None)
            from run_capabilities import sha
            for answer, missing, known in ((None, 1, None), (off, 0, False), (on, 0, None)):
                second = dict(two, off=answer, on=answer)
                out.write_text(json.dumps(one)+"\n"+json.dumps(second)+"\n", encoding="utf-8")
                meta = dict(schema="decision-capability-v1", mode="impact", scope=name, rows=2,
                            input_sha256=sha(inp), output_sha256=sha(out))
                out.with_suffix(".manifest.json").write_text(json.dumps(meta), encoding="utf-8")
                report = score(inp, out, target)
                self.assertEqual(report["impact"]["adopted_correct"], 1)
                self.assertEqual(report["local_coverage"]["unmeasured"], missing)
                self.assertIs(report["local_coverage"]["all_rows_correct"], known)
