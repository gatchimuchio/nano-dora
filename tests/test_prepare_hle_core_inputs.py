from __future__ import annotations

import sys
import json
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))

from prepare_hle_core_inputs import DECLINE_TEXT, parse_options, prepare


class HleCoreInputPreparationTest(unittest.TestCase):
    def test_parses_parenthesized_and_wrapped_options(self):
        body, candidates, labels = parse_options(
            "Question text\n\n(A) First answer\n(B) Second answer\ncontinues here\n"
            "(C) Third answer\n(D) Fourth answer\n(E) Fifth answer"
        )
        self.assertEqual(body, "Question text")
        self.assertEqual(labels, list("ABCDE"))
        self.assertEqual(candidates[1], "Second answer\ncontinues here")

    def test_uses_the_rightmost_block_when_equal_length_lists_are_present(self):
        body, candidates, labels = parse_options(
            "Question with a list\nA. first old\nB. second old\nC. third old\n"
            "D. fourth old\nE. fifth old\nMore question text\n"
            "A. first final\nB. second final\nC. third final\nD. fourth final\nE. fifth final"
        )
        self.assertIn("A. first old", body)
        self.assertEqual(labels, list("ABCDE"))
        self.assertEqual(candidates[0], "first final")
        self.assertEqual(candidates[-1], "fifth final")

    def test_empty_marker_line_keeps_multiline_choice_text_and_following_labels(self):
        body, candidates, labels = parse_options(
            "Question\nA. alpha\nB. beta\nC. gamma\nD. delta\nE. epsilon\n"
            "F. zeta\nG. eta\nH.\n  theta continuation\nI. iota\nJ. kappa"
        )
        self.assertEqual(body, "Question")
        self.assertEqual(labels, list("ABCDEFGHIJ"))
        self.assertEqual(candidates[7], "theta continuation")
        self.assertEqual(candidates[-1], "kappa")

    def test_missing_or_short_option_block_fails(self):
        with self.assertRaisesRegex(ValueError, "No complete"):
            parse_options("Question\nA. alpha\nB. beta")

    def test_prepare_writes_private_core_contract_and_keeps_targets_separate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "inputs").mkdir()
            (root / "targets").mkdir()
            source_input = root / "inputs/source.jsonl"
            source_target = root / "targets/source.jsonl"
            source_rows = []
            target_rows = []
            for index in range(509):
                request_id = f"hle-{index + 1:04d}"
                source_rows.append({
                    "request_id": request_id,
                    "question": "Choose one\nA. first\nB. second\nC. third\nD. fourth\nE. fifth",
                })
                target_rows.append({"request_id": request_id, "source_id": f"src-{index}", "answer_letter": "C"})
            source_input.write_text("".join(json.dumps(row) + "\n" for row in source_rows), encoding="utf-8")
            source_target.write_text("".join(json.dumps(row) + "\n" for row in target_rows), encoding="utf-8")

            manifest = prepare(source_input, source_target, root)

            input_rows = [json.loads(line) for line in (root / "inputs/hle-multichoice-v1.1-canonical-decline-509.jsonl").read_text(encoding="utf-8").splitlines()]
            output_targets = [json.loads(line) for line in (root / "targets/hle-multichoice-v1.1-canonical-decline-509.jsonl").read_text(encoding="utf-8").splitlines()]
            mappings = [json.loads(line) for line in (root / "hle-core-input-map.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(input_rows), 509)
            self.assertEqual(input_rows[0]["candidates"][-1], DECLINE_TEXT)
            self.assertEqual(output_targets[0]["target_index"], 2)
            self.assertEqual(output_targets[0]["decline_index"], 5)
            self.assertEqual(mappings[0]["source_id"], "src-0")
            self.assertEqual(mappings[0]["answer_letter"], "C")
            self.assertEqual(manifest["targets_loaded_by_runner"], False)


if __name__ == "__main__":
    unittest.main()
