"""Offline validation of the encrypted module-evidence payload boundary."""

from __future__ import annotations

import hashlib
import json
import sys
import unittest
from pathlib import Path


MODULE_DIR = Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"
sys.path.insert(0, str(MODULE_DIR))

from module_state import make_payload, open_payload


def encoded(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class MMLUProModuleStateTests(unittest.TestCase):
    def test_payload_contains_only_sealed_predictions_and_manifest(self):
        row = {
            "id": 123, "n": 4, "input_sha256": "a" * 64,
            "off_status": "COMMIT", "off_choice": "A", "on_status": "COMMIT", "on_choice": "B",
            "module_fired": True, "module_accepted": True,
            "module_name": "MMLU-Pro structured calculation", "module_rule": "fixture",
            "module_proof_sha256": "b" * 64,
        }
        prediction_bytes = encoded(row) + b"\n"
        manifest = {"predictions_sha256": sha(prediction_bytes), "rows": 1,
                    "gold_available_to_inference": False}
        manifest_bytes = json.dumps(manifest).encode()
        restored = open_payload(make_payload(prediction_bytes, manifest_bytes))
        self.assertEqual(set(restored), {"predictions.jsonl", "predictions_manifest.json"})
        self.assertEqual(restored["predictions.jsonl"], prediction_bytes)
        self.assertNotIn(b"question", restored["predictions.jsonl"])
        self.assertNotIn(b"gold_answer", restored["predictions.jsonl"])

    def test_payload_rejects_question_text_and_stale_hashes(self):
        row = {
            "id": 123, "n": 4, "input_sha256": "a" * 64,
            "off_status": "COMMIT", "off_choice": "A", "on_status": "COMMIT", "on_choice": "B",
            "module_fired": True, "module_accepted": True,
            "module_name": "MMLU-Pro structured calculation", "module_rule": "fixture",
            "module_proof_sha256": "b" * 64, "question": "leak",
        }
        data = encoded(row) + b"\n"
        manifest = json.dumps({"predictions_sha256": sha(data), "rows": 1,
                               "gold_available_to_inference": False}).encode()
        with self.assertRaisesRegex(ValueError, "invalid row shape"):
            make_payload(data, manifest)

        row.pop("question")
        data = encoded(row) + b"\n"
        stale_manifest = json.dumps({"predictions_sha256": "0" * 64, "rows": 1,
                                     "gold_available_to_inference": False}).encode()
        with self.assertRaisesRegex(ValueError, "hash does not match"):
            make_payload(data, stale_manifest)


if __name__ == "__main__":
    unittest.main()
