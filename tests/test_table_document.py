# SPDX-License-Identifier: Apache-2.0
"""Synthetic, answer-independent document table and public API checks."""
import unittest
from types import SimpleNamespace
from nanodora import 判断, 支援設定
from nanodora.document_support import inspect_document, parse_request, 文書項目作用
from nanodora.table_support import tables
from minidora.参照 import 参照記録


TABLE = """# Current inspection schedule

| Unit ID | Inspection interval | Status |
| --- | --- | --- |
| P-102 | 30 days | Closed |
| P-103 | 90 days | Active |
| P-104 | 120 days | Closed |
"""


def ref(text, identifier="table"):
    return 参照記録(identifier, "Synthetic equipment register", text,
                  "Independent synthetic material", "test")


def evaluate(question, choices, refs):
    action = 文書項目作用(question, choices, refs)
    context = SimpleNamespace(現在=SimpleNamespace(表層=question),
                              参照状態=[SimpleNamespace(識別子=r.識別子, 証拠利用可=True) for r in refs])
    candidates = [(str(i), SimpleNamespace(表層=c, 証拠利用可=True)) for i,c in enumerate(choices)]
    return action, action.評価群(context, candidates)


class TableDocumentTests(unittest.TestCase):
    def test_exact_subject_column_and_provenance(self):
        q = "What is the inspection interval for unit ID P-103?"
        candidates = ("30 days", "90 days", "120 days")
        action, evidence = evaluate(q, candidates, (ref(TABLE),))
        self.assertEqual(set(evidence), {"1"})
        matches = action._matching_fields()
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].key, ("unit id", "p-103"))
        self.assertEqual(matches[0].line, 6)
        self.assertIn("| Unit ID | Inspection interval | Status |", matches[0].raw)
        self.assertIn("| P-103 | 90 days | Active |", matches[0].raw)
        _, reverse = evaluate(q, candidates[::-1], (ref(TABLE),))
        self.assertEqual(set(reverse), {"1"})
        _, changed = evaluate(q, ("90 days", "120 days", "30 days"), (ref(TABLE),))
        self.assertEqual(set(changed), {"0"})

    def test_row_selector_and_missing_value(self):
        for q in ("What is the inspection interval for 'P-103'?",
                  "What is the inspection interval where unit ID = P-103?"):
            _, evidence = evaluate(q, ("30 days", "90 days", "120 days"), (ref(TABLE),))
            self.assertEqual(set(evidence), {"1"})
        q = "Is the inspection interval for unit ID P-103 listed as 30 days?"
        _, evidence = evaluate(q, ("Yes", "No"), (ref(TABLE),))
        self.assertEqual(set(evidence), {"1"})
        q = "What is the inspection interval for unit ID P-10?"
        action, evidence = evaluate(q, ("30 days", "90 days", "120 days"), (ref(TABLE),))
        self.assertTrue(action.applicable)
        self.assertFalse(evidence)
        q = "Is the inspection interval for unit ID P-103 listed as 30 days?"
        _, evidence = evaluate(q, ("Yes", "No"), (ref(TABLE.replace("90 days", "not specified")),))
        self.assertFalse(evidence)

    def test_conflicts_scope_and_bad_table_shape(self):
        q = "What is the inspection interval for P-103?"
        c = ("30 days", "90 days", "120 days")
        self.assertFalse(evaluate(q,c,(ref(TABLE),ref(TABLE.replace("90 days","30 days"),"conflict")))[1])
        self.assertFalse(evaluate(q,c,(ref(TABLE),ref(TABLE.replace("Unit ID","Part ID"),"ambiguous")))[1])
        for invalid in (
            TABLE.replace("P-104","P-103"),
            TABLE.replace("| P-103 | 90 days | Active |","| P-103 | 90 days |"),
            TABLE.replace("Current inspection schedule","Draft inspection schedule\n## Section"),
            TABLE.replace("Active","Hypothetical"),
            TABLE.replace("Status","Inspection interval"),
            "\x60\x60\x60md\n"+TABLE+"\x60\x60\x60",
        ):
            self.assertFalse(evaluate(q,c,(ref(invalid),))[1], invalid)

    def test_tsv_and_flat_field_compatibility(self):
        source = "Unit ID\tInspection interval\tStatus\nP-102\t30 days\tClosed\nP-103\t90 days\tActive"
        q = "What is the inspection interval for unit ID P-103?"
        self.assertEqual(set(evaluate(q,("30 days","90 days"),(ref(source),))[1]),{"1"})
        plain = ref("Inspection interval: 90 days")
        self.assertEqual(set(evaluate("What is the inspection interval?",("30 days","90 days"),(plain,))[1]),{"1"})
        self.assertIsNone(parse_request("Please invent a plausible interval"))
        self.assertFalse(tables("Unstructured paragraph with a | pipe"))
        self.assertEqual(len(tuple(inspect_document("t",source))),4)

    def test_public_api_uses_table_relation(self):
        result = 判断({"問い": "What is the inspection interval for unit ID P-103?",
                       "候補": ["30 days", "90 days", "120 days"],
                       "資料": [{"識別子": "reg", "本文": TABLE, "出典": "synthetic register"}]},
                      支援=支援設定())
        self.assertEqual(result["状態"], "COMMIT", result)
        self.assertEqual(result["採用"]["本文"], "90 days")
        self.assertTrue(any("文書項目" in e["関係"] for e in result["支援観測"]["能力根拠"]))


if __name__ == "__main__":
    unittest.main()
