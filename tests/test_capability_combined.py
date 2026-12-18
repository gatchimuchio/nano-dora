"""Integration checks on changed identifiers, ordering and expert conflicts."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import json

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules import combined
from modules.capability import SCOPES, propose, verify, admit
from modules.evidence import Evidence
from run_capabilities import run, source_hash
from test_capability_integration import fixtures


class CombinedTests(unittest.TestCase):
    def test_unlabelled_selection_and_order(self):
        for name, row, expected in fixtures():
            with self.subTest(name=name):
                unseen = dict(row, request_id="example")
                p = propose("combined", unseen)
                self.assertIsNotNone(p)
                self.assertEqual(p.evidence.index, expected)
                self.assertTrue(verify("combined", unseen, p))
                self.assertEqual(p, propose("combined", row))
                other = dict(unseen, candidates=row["candidates"][::-1])
                self.assertFalse(verify("combined", other, p))
                self.assertEqual(propose("combined", other).evidence.index, len(row["candidates"])-1-expected)
                response = admit("combined", unseen, p)
                self.assertEqual(response["採用"]["本文"], row["candidates"][expected])

    def test_one_conflict_is_not_outvoted(self):
        a = Evidence(0, "a", ("x",))
        b = Evidence(1, "b", ("y",))
        with patch.object(combined, "_claims", return_value=(("a", a), ("c", a), ("b", b))):
            self.assertIsNone(combined.propose("test", ["a","b"], (), "choice"))
            self.assertFalse(combined.verify("test", ["a","b"], (), "choice", a))

    def test_combined_manifest(self):
        with tempfile.TemporaryDirectory() as root:
            name, row, _ = next(fixtures())
            src = Path(root) / "input.jsonl"
            dest = Path(root) / "output.jsonl"
            src.write_text(json.dumps(dict(row, question="Which unobserved value?"))+"\n", encoding="utf-8")
            meta = run(name, src, dest, combined=True)
            self.assertEqual(meta["scope"], name)
            self.assertEqual(meta["configuration"], "combined")
            self.assertEqual(meta["source_sha256"], source_hash("combined"))
            for domain in SCOPES:
                self.assertIn(f"modules/{domain}/proof.py", meta["source_sha256"])
