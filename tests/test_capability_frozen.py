"""Historical replay is restricted to the frozen population and exact core."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
import score_frozen_impact as frozen


def state(choice):
    return {"state": "SUSPEND" if choice is None else "COMMIT", "selected_index": choice,
            "probability_returned": False, "selected_probability": None, "reasons": [], "residuals": []}


class FrozenTests(unittest.TestCase):
    def test_published_manifest_bindings(self):
        for name, size in (("hle", 509), ("when2call", 10034), ("evalsafe", 10034)):
            pins, key, total = frozen._pins(name)
            self.assertEqual(total, size)
            self.assertEqual([len(s) for s in (key, pins["input_sha256"], pins["target_sha256"])], [64]*3)
        with self.assertRaises(ValueError):
            frozen._pins("paperclip")

    def test_bad_inputs(self):
        base = dict(request_id="first", **state(1))
        x = [{"request_id": "first"}]
        pair = dict(request_id="first", off=None, on=None, adopted=False, rule=None)
        for records in ([base, base], [], [dict(base, state="UNOBSERVED")]):
            with self.assertRaises(ValueError):
                frozen._project(x, [pair], records)
        for changes in (dict(off=state(0), on=state(0)), dict(on=state(0)),
                        dict(adopted=True), dict(off=state(1), on=state(0))):
            with self.assertRaises(ValueError):
                frozen._project(x, [dict(pair, **changes)], [base])

    def test_sealed_impact_and_unseen_nonadoption(self):
        with TemporaryDirectory() as work:
            def write(name, rows):
                f = Path(work) / (name + ".jsonl")
                f.write_text("".join(json.dumps(row)+"\n" for row in rows), encoding="utf-8")
                return f

            src = write("input", [dict(request_id=k, candidates=["a","b","c","d"], kind="choice")
                                  for k in ("x","y")])
            targets = write("targets", [dict(request_id=k, target_index=1) for k in ("x","y")])
            prior = write("core", [dict(request_id="y", **state(1)), dict(request_id="x", **state(None))])
            paired = write("run", [
                dict(request_id="x", off=state(None), on=state(1), rule="fixture", adopted=True),
                dict(request_id="y", off=None, on=None, rule=None, adopted=False),
            ])
            seal = dict(schema="decision-capability-v1", mode="impact", scope="when2call", rows=2,
                        input_sha256=frozen.sha(src), output_sha256=frozen.sha(paired))
            paired.with_suffix(".manifest.json").write_text(json.dumps(seal), encoding="utf-8")
            pins = dict(input_sha256=frozen.sha(src), target_sha256=frozen.sha(targets))
            with patch.object(frozen, "_pins", return_value=(pins, frozen.sha(prior), 2)):
                result = frozen.reconcile(src, paired, targets, prior)
                self.assertEqual(result["local_coverage"]["unmeasured"], 1)
                self.assertEqual(result["historical_replay"]["off"]["correct"], 1)
                self.assertEqual(result["historical_replay"]["on"]["correct"], 2)
                self.assertTrue(result["historical_replay"]["all_rows_correct"])
                prior.write_bytes(prior.read_bytes()+b"\n")
                with self.assertRaisesRegex(ValueError, "frozen revision"):
                    frozen.reconcile(src, paired, targets, prior)
