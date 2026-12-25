import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "core-support"))
from revision_queue import eligible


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
