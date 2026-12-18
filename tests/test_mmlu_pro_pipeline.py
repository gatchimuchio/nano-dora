"""Offline tests for score isolation and sealed MMLU-Pro A/B scoring."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


MODULE_DIR = Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"
sys.path.insert(0, str(MODULE_DIR))

import prepare_module_inputs as prepare
import score_mmlu_pro_module as score


def encoded(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class MMLUProPipelineTests(unittest.TestCase):
    def make_fixture(self, root: Path):
        work = root / "work"
        data = work / "datasource"
        rows_dir = work / "core_live" / "run" / "rows"
        data.mkdir(parents=True)
        rows_dir.mkdir(parents=True)
        questions = [
            {"question_id": 1, "question": "Which option is first?", "options": ["first", "second"]},
            {"question_id": 2, "question": "Which option is second?", "options": ["first", "second"]},
        ]
        question_bytes = b"\n".join(encoded(row) for row in questions) + b"\n"
        labels = [
            {"question_id": 1, "answer": "A", "answer_index": 0, "category": "math"},
            {"question_id": 2, "answer": "B", "answer_index": 1, "category": "science"},
        ]
        labels_bytes = b"\n".join(encoded(row) for row in labels) + b"\n"
        parquet_bytes = b"fixture-parquet-bytes"
        order_bytes = b"[1,2]"
        (data / "questions.jsonl").write_bytes(question_bytes)
        (data / "labels.jsonl").write_bytes(labels_bytes)
        (data / "test.parquet").write_bytes(parquet_bytes)
        (work / "core_live" / "order.json").write_bytes(order_bytes)
        (work / "progress.json").write_bytes(encoded({"state": "COMPLETE", "completed": 2,
                                                        "target": 2, "remaining": 0}))
        baseline = []
        for index, row in enumerate(questions):
            input_hash = sha(encoded([row["question"], row["options"]]))
            prediction = {
                "id": row["question_id"], "n": len(row["options"]), "input_sha256": input_hash,
                "off_status": "COMMIT", "off_choice": "A",
            }
            baseline.append(prediction)
            (rows_dir / f"{row['question_id']}.json").write_bytes(encoded(prediction))
        report = {
            "benchmark": "TIGER-Lab/MMLU-Pro", "mode": "core_only",
            "source_archive_sha256": "source-fixture",
            "measurement": {
                "complete": True, "target": 2, "completed": 2,
                "verification": {"outcome": "matched", "rows": 2},
                "overall": {"n": 2, "answered": 2, "correct": 1, "incorrect": 1,
                            "suspended": 0, "fail": 0},
            },
        }
        report_path = root / "core-report.json"
        report_path.write_bytes(json.dumps(report).encode())
        return work, questions, labels, question_bytes, labels_bytes, parquet_bytes, order_bytes, baseline, report_path

    def test_prepare_copies_only_question_order_and_sealed_core_outputs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (work, questions, _labels, question_bytes, labels_bytes, parquet_bytes,
             order_bytes, _baseline, report_path) = self.make_fixture(root)
            source_hash = "source-fixture"
            input_dir = root / "inference"
            with patch.multiple(
                prepare,
                TARGET=2,
                SOURCE_ARCHIVE_SHA256=source_hash,
                QUESTIONS_SHA256=sha(question_bytes),
                LABELS_SHA256=sha(labels_bytes),
                PARQUET_SHA256=sha(parquet_bytes),
                ORDER_SHA256=sha(order_bytes),
            ), patch.object(sys, "argv", ["prepare", "--work-dir", str(work), "--input-dir", str(input_dir),
                                            "--baseline-report", str(report_path)]):
                prepare.main()
            self.assertEqual(set(path.name for path in input_dir.iterdir()), {
                "questions.jsonl", "order.json", "baseline.jsonl", "input_manifest.json",
            })
            content = b"".join(path.read_bytes() for path in input_dir.iterdir())
            self.assertNotIn(b"labels.jsonl", content)
            self.assertNotIn(b"fixture-parquet-bytes", content)
            self.assertNotIn(b"answer_index", content)
            self.assertEqual((input_dir / "questions.jsonl").read_bytes(), question_bytes)

    def test_prepare_rejects_gold_fields_in_question_source(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (work, questions, _labels, question_bytes, labels_bytes, parquet_bytes,
             order_bytes, _baseline, report_path) = self.make_fixture(root)
            bad = dict(questions[0], answer="A")
            altered = [bad, questions[1]]
            bad_bytes = b"\n".join(encoded(row) for row in altered) + b"\n"
            (work / "datasource" / "questions.jsonl").write_bytes(bad_bytes)
            input_dir = root / "inference"
            with patch.multiple(
                prepare,
                TARGET=2,
                SOURCE_ARCHIVE_SHA256="source-fixture",
                QUESTIONS_SHA256=sha(bad_bytes),
                LABELS_SHA256=sha(labels_bytes),
                PARQUET_SHA256=sha(parquet_bytes),
                ORDER_SHA256=sha(order_bytes),
            ), patch.object(sys, "argv", ["prepare", "--work-dir", str(work), "--input-dir", str(input_dir),
                                            "--baseline-report", str(report_path)]):
                with self.assertRaisesRegex(ValueError, "outside the inference contract"):
                    prepare.main()

    def test_scorer_reports_paired_change_after_baseline_match(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            questions = [
                {"question_id": 1, "question": "Which option is first?", "options": ["first", "second"]},
                {"question_id": 2, "question": "Which option is second?", "options": ["first", "second"]},
            ]
            labels = [
                {"question_id": 1, "answer": "A", "answer_index": 0, "category": "math"},
                {"question_id": 2, "answer": "B", "answer_index": 1, "category": "science"},
            ]
            questions_path = root / "questions.jsonl"
            labels_path = root / "labels.jsonl"
            parquet_path = root / "test.parquet"
            question_bytes = b"\n".join(encoded(row) for row in questions) + b"\n"
            labels_bytes = b"\n".join(encoded(row) for row in labels) + b"\n"
            parquet_bytes = b"fixture-parquet-bytes"
            questions_path.write_bytes(question_bytes)
            labels_path.write_bytes(labels_bytes)
            parquet_path.write_bytes(parquet_bytes)
            proof_hash = "a" * 64
            predictions = [
                {"id": 1, "n": 2, "input_sha256": sha(encoded([questions[0]["question"], questions[0]["options"]])),
                 "off_status": "COMMIT", "off_choice": "A", "on_status": "COMMIT", "on_choice": "A",
                 "module_fired": False, "module_accepted": False, "module_name": None,
                 "module_rule": None, "module_proof_sha256": None},
                {"id": 2, "n": 2, "input_sha256": sha(encoded([questions[1]["question"], questions[1]["options"]])),
                 "off_status": "COMMIT", "off_choice": "A", "on_status": "COMMIT", "on_choice": "B",
                 "module_fired": True, "module_accepted": True, "module_name": score.MODULE_NAME,
                 "module_rule": "fixture_rule", "module_proof_sha256": proof_hash},
            ]
            prediction_bytes = b"\n".join(encoded(row) for row in predictions) + b"\n"
            prediction_path = root / "predictions.jsonl"
            prediction_path.write_bytes(prediction_bytes)
            manifest = {
                "predictions_sha256": sha(prediction_bytes), "rows": 2,
                "questions_sha256": sha(question_bytes), "order_sha256": "order-fixture",
                "source_archive_sha256": "source-fixture", "baseline_run_id": score.BASELINE_RUN_ID,
                "baseline_source_commit": score.BASELINE_SOURCE_COMMIT,
                "module_source_commit": "module-commit", "module_name": score.MODULE_NAME,
                "module_version": score.MODULE_VERSION,
            }
            manifest_path = root / "manifest.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            baseline_report = {
                "source_archive_sha256": "source-fixture",
                "measurement": {
                    "complete": True, "verification": {"outcome": "matched"},
                    "overall": {"n": 2, "answered": 2, "correct": 1, "incorrect": 1,
                                "suspended": 0, "fail": 0},
                    "categories": [
                        {"category": "math", "n": 1, "answered": 1, "correct": 1,
                         "incorrect": 0, "suspended": 0, "fail": 0},
                        {"category": "science", "n": 1, "answered": 1, "correct": 0,
                         "incorrect": 1, "suspended": 0, "fail": 0},
                    ],
                },
            }
            baseline_path = root / "baseline.json"
            baseline_path.write_text(json.dumps(baseline_report), encoding="utf-8")
            output_path = root / "result.json"
            with patch.multiple(
                score,
                TARGET=2,
                QUESTIONS_SHA256=sha(question_bytes),
                LABELS_SHA256=sha(labels_bytes),
                PARQUET_SHA256=sha(parquet_bytes),
                SOURCE_ARCHIVE_SHA256="source-fixture",
                ORDER_SHA256="order-fixture",
            ), patch.object(sys, "argv", ["score", "--predictions", str(prediction_path), "--predictions-manifest",
                                            str(manifest_path), "--labels", str(labels_path), "--test-parquet",
                                            str(parquet_path), "--questions", str(questions_path), "--baseline-report",
                                            str(baseline_path), "--expected-source-commit", "module-commit",
                                            "--output", str(output_path)]):
                score.main()
            result = json.loads(output_path.read_text("utf-8"))
            self.assertEqual(result["baseline"]["correct"], 1)
            self.assertEqual(result["module_on"]["correct"], 2)
            self.assertEqual(result["module"]["improvements"], 1)
            self.assertEqual(result["module"]["regressions"], 0)
            self.assertEqual(result["module"]["by_rule"]["fixture_rule"]["fires"], 1)
            self.assertEqual(result["module"]["by_rule"]["fixture_rule"]["accepted_precision_pct"], 100.0)
            self.assertFalse(result["data_policy"]["gold_answers_in_report"])


if __name__ == "__main__":
    unittest.main()
