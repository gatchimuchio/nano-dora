# SPDX-License-Identifier: Apache-2.0
"""Exercise the installed CLI from fresh interpreters, including different hash seeds."""

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "ideal-gas.jsonl"


class CLIRepeatability(unittest.TestCase):
    def test_ten_fresh_processes_per_setting(self):
        for enabled in (False, True):
            with self.subTest(scientific_modules=enabled):
                cmd = [sys.executable, "-m", "nanodora"]
                if enabled:
                    cmd.append("--scientific-modules")
                cmd.append(str(EXAMPLE))
                outputs = [
                    subprocess.check_output(
                        cmd, env={**os.environ, "PYTHONHASHSEED": str(seed)}, timeout=60
                    )
                    for seed in range(1, 11)
                ]
                self.assertEqual(len(set(outputs)), 1, "CLI stdout changed across processes")
                result = json.loads(outputs[0])
                if enabled:
                    self.assertEqual(result["状態"], "COMMIT")
                    self.assertEqual(result["採用"], {"ラベル": "B", "本文": "49.2 L"})
                    self.assertEqual(result["科学計算根拠"]["law"], "ideal_gas_equation")
                else:
                    self.assertEqual(result["状態"], "SUSPEND")
                    self.assertIsNone(result["採用"])
                    self.assertIn("HDS選択:観測不足", result["残差"])
