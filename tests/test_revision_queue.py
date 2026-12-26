import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "core-support"))
from revision_queue import eligible,dispatch
from unittest.mock import patch
import json


class QueueTests(unittest.TestCase):
    def test_no_overlap(self):
        for status in ("queued", "in_progress", "waiting", "pending", "requested"):
            self.assertFalse(eligible([{"status": status, "head_sha": "old"}],
                                      "new", lambda v: v)[0])

    def test_only_changed_revision(self):
        old = [{"status": "completed", "head_sha": "old"}]
        self.assertTrue(eligible(old, "different", lambda v: v)[0])
        self.assertFalse(eligible(old, "old", lambda v: v)[0])
        self.assertTrue(eligible([], "new", lambda v: v)[0])


    def test_nested_workflow_dispatch_inputs(self):
        with patch("revision_queue.subprocess.run") as run:
            dispatch("repos/example/repo/actions/workflows/core-support.yml")
        args,kwargs=run.call_args
        self.assertEqual(args[0],["gh","api","--method","POST","repos/example/repo/actions/workflows/core-support.yml/dispatches","--input","-"])
        self.assertEqual(json.loads(kwargs["input"]),{"ref":"main","inputs":{"cohort":"mmlu","live_smoke":False}})
        self.assertTrue(kwargs["check"])
        self.assertTrue(kwargs["text"])
