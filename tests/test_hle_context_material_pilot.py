from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index" / "experiments"))

from hle_context_material_pilot import (
    DATASET,
    INPUT_NAME,
    prepare_input,
    prepare_option_pilot,
    seal_target_subset,
)


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class HleContextMaterialPilotTest(unittest.TestCase):
    def test_prepare_reads_inputs_only(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source_root = root / "source"
            pilot_root = root / "pilot"
            write_jsonl(source_root / "inputs" / INPUT_NAME, [
                {"request_id": "hle-short", "question": "short", "candidates": ["a", "b"], "materials": []},
                {"request_id": "hle-long", "question": "x" * 12, "candidates": ["a", "b"], "materials": []},
            ])

            manifest = prepare_input(source_root, pilot_root, 10)

            selected = [json.loads(line) for line in (pilot_root / "inputs" / INPUT_NAME).read_text().splitlines()]
            self.assertEqual([row["request_id"] for row in selected], ["hle-long"])
            self.assertFalse((pilot_root / "targets").exists())
            self.assertFalse(manifest["targets_read"])
            self.assertEqual(manifest["pilot_rows"], 1)

    def test_prepare_option_pilot_selects_only_from_input_choice_count(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source_root = root / "source"
            pilot_root = root / "pilot"
            rows = [
                {"request_id": "hle-1", "question": "q", "candidates": ["a", "b", "I don't know"], "materials": []},
                {"request_id": "hle-2", "question": "q", "candidates": ["a", "b", "c", "I don't know"], "materials": []},
                {"request_id": "hle-3", "question": "q", "candidates": ["a", "b", "c", "d", "I don't know"], "materials": []},
            ]
            write_jsonl(source_root / "inputs" / INPUT_NAME, rows)

            manifest = prepare_option_pilot(source_root, pilot_root, 3, 1)

            selected = [json.loads(line) for line in (pilot_root / "inputs" / INPUT_NAME).read_text().splitlines()]
            self.assertEqual([row["request_id"] for row in selected], ["hle-2"])
            self.assertEqual(manifest["eligible_rows"], 2)
            self.assertFalse(manifest["targets_read"])
            self.assertFalse((pilot_root / "targets").exists())

    def test_targets_are_written_only_after_sealed_completion(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source_root = root / "source"
            pilot_root = root / "pilot"
            pilot_input = pilot_root / "inputs" / INPUT_NAME
            pilot_rows = [{"request_id": "hle-1", "question": "Q", "candidates": ["a", "b"], "materials": []}]
            source_targets = [{"request_id": "hle-1", "target_index": 0, "answer_count": 2, "decline_index": 2}]
            write_jsonl(pilot_input, pilot_rows)
            source_target_path = source_root / "targets" / INPUT_NAME
            write_jsonl(source_target_path, source_targets)
            results = pilot_root / "runs" / "pilot-results.jsonl"
            result_rows = [{"request_id": "hle-1", "state": "SUSPEND", "selected_index": None}]
            write_jsonl(results, result_rows)
            (results.with_suffix(".state.json")).write_text(json.dumps({
                "status": "COMPLETE",
                "result_sha256": file_hash(results),
                "targets_loaded_by_runner": False,
                "input_files": [{"sha256": file_hash(pilot_input)}],
            }), encoding="utf-8")

            manifest = seal_target_subset(source_root, pilot_root, results)

            target_path = pilot_root / "targets" / INPUT_NAME
            self.assertEqual(json.loads(target_path.read_text().splitlines()[0]), source_targets[0])
            self.assertTrue(manifest["targets_read_after_inference_complete"])
            self.assertFalse(manifest["targets_loaded_by_runner"])
            self.assertEqual(manifest["dataset"], DATASET)

    def test_incomplete_or_unsealed_results_do_not_create_targets(self):
        for state_updates in (
            {"status": "RUNNING"},
            {"status": "COMPLETE", "result_sha256": "wrong"},
        ):
            with self.subTest(state_updates=state_updates), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                source_root = root / "source"
                pilot_root = root / "pilot"
                pilot_input = pilot_root / "inputs" / INPUT_NAME
                write_jsonl(pilot_input, [{"request_id": "hle-1", "question": "Q", "candidates": ["a", "b"], "materials": []}])
                write_jsonl(source_root / "targets" / INPUT_NAME, [
                    {"request_id": "hle-1", "target_index": 0, "answer_count": 2, "decline_index": 2},
                ])
                results = pilot_root / "runs" / "pilot-results.jsonl"
                write_jsonl(results, [{"request_id": "hle-1", "state": "SUSPEND"}])
                state = {
                    "status": "COMPLETE",
                    "result_sha256": file_hash(results),
                    "targets_loaded_by_runner": False,
                    "input_files": [{"sha256": file_hash(pilot_input)}],
                    **state_updates,
                }
                results.with_suffix(".state.json").write_text(json.dumps(state), encoding="utf-8")

                with self.assertRaises(SystemExit):
                    seal_target_subset(source_root, pilot_root, results)
                self.assertFalse((pilot_root / "targets" / INPUT_NAME).exists())


if __name__ == "__main__":
    unittest.main()
