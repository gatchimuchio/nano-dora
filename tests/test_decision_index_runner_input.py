from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))

from run_core_public import dataset_key, read_jsonl


class DecisionIndexRunnerInputTest(unittest.TestCase):
    def test_dataset_key_recognizes_hle_requests(self):
        self.assertEqual(
            dataset_key("hle-0001"),
            "hle-multichoice-v1.1-canonical-decline-509",
        )

    def test_reader_preserves_unicode_line_separator_inside_jsonl_record(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.jsonl"
            path.write_text(
                json.dumps({"question": "first\u2028second"}, ensure_ascii=False) + "\n"
                + json.dumps({"question": "next row"}) + "\n",
                encoding="utf-8",
            )

            self.assertEqual(
                read_jsonl(path),
                [{"question": "first\u2028second"}, {"question": "next row"}],
            )


if __name__ == "__main__":
    unittest.main()
