"""The unreferenced local core and frozen LIVE numbers are separate."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
import score_local_impact as scorer


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.source = [{"question": q, "options": ["x", "y"], "answer": "A", "answer_index": 0}
                       for q in ("first", "second", "third")]
        rows = []
        for r in self.source:
            digest = sha256(json.dumps([r["question"], r["options"]], separators=(",", ":")).encode()).hexdigest()
            rows.append({"digest": digest, "pair": None})
        rows[0]["pair"] = dict(adopted=True, off_state="SUSPEND", off=None, on=0, rule="synthetic")
        rows[1]["baseline"] = dict(off_state="COMMIT", off=0)
        rows[2]["baseline"] = dict(off_state="FAIL", off=None)
        self.data = {"mode": "all_rows", "version": "fixture", "rows": rows}

    def score(self, data):
        with patch.object(scorer, "TARGET", len(self.source)):
            return scorer.summarize(self.source, data)

    def test_only_proposal_can_change_a_selection(self):
        result = self.score(self.data)
        self.assertEqual(result["impact"]["adopted"], 1)
        self.assertEqual(result["off"]["correct"], 1)
        self.assertEqual(result["on"]["correct"], 2)
        self.assertEqual(result["on"]["state_counts"], {"COMMIT": 2, "FAIL": 1})
        self.assertEqual(result["on"]["unanswered"], 1)
        self.assertFalse(result["local_coverage"]["all_rows_correct"])
        self.data["rows"][2]["baseline"] = dict(off_state="COMMIT", off=0)
        self.assertTrue(self.score(self.data)["local_coverage"]["all_rows_correct"])

    def test_never_promote_unmeasured_rows_to_correct(self):
        self.data.pop("mode")
        for row in self.data["rows"]:
            row.pop("baseline", None)
        result = self.score(self.data)
        self.assertEqual(result["local_coverage"]["unmeasured"], 2)
        self.assertIsNone(result["local_coverage"]["all_rows_correct"])
        self.assertNotIn("on", result)

    def test_missing_duplicate_or_malformed_baseline_cannot_score(self):
        for invalid in (None, {}, {"off_state": "SUSPEND", "off": 0},
                        {"off_state": "COMMIT", "off": True}, {"off_state": "COMMIT", "off": 2},
                        {"off_state": "COMMIT", "off": 1, "on": 0}):
            data = deepcopy(self.data)
            data["rows"][1]["baseline"] = invalid
            with self.assertRaises(ValueError):
                self.score(data)
        self.data["rows"][0]["baseline"] = dict(off_state="COMMIT", off=1)
        with self.assertRaises(ValueError):
            self.score(self.data)
        self.data["rows"][0].pop("baseline")
        self.data["rows"][2].pop("baseline")
        with self.assertRaises(ValueError):
            self.score(self.data)

    def test_reordering_and_unauthorized_change_are_rejected(self):
        self.data["rows"][0]["pair"]["adopted"] = False
        with self.assertRaises(ValueError):
            self.score(self.data)
        self.data["rows"][0]["pair"]["adopted"] = True
        self.data["rows"].reverse()
        with self.assertRaises(ValueError):
            self.score(self.data)
