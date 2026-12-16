"""Offline tests of the MMLU-Pro handoff. Never fetch data or launch inference."""

import importlib.util
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

PATH = Path(__file__).resolve().parents[1] / "benchmarks/mmlu-pro/resume_core.py"
module = importlib.util.spec_from_file_location("resume_core", PATH)
resume = importlib.util.module_from_spec(module)
module.loader.exec_module(resume)


class MMLUProResume(unittest.TestCase):
    def setUp(self):
        self.data = {name: b"" for name in resume.REQUIRED}
        self.data[resume.ROWS + "1.json"] = b"{}"
        self.data["core_live/runner.py"] = b"fixture"
        self.progress = dict(target=2, completed=1, remaining=1,
                             state="PARTIAL_FIXED_PREFIX", overall=dict(n=1, correct=0, fail=0))
        override = patch.dict(resume.SPEC, {
            "pinned_sha256": {"core_live/runner.py": resume.digest(b"fixture")},
            "progress": {"completed": 1, "remaining": 1, "target": 2},
            "fixed_prefix": {"scored": 1, "correct": 0},
        })
        override.start()
        self.addCleanup(override.stop)

    def archive(self):
        self.data["progress.json"] = json.dumps(self.progress).encode()
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as out:
            for name, data in self.data.items():
                out.writestr(name, data)
            out.writestr("SHA256SUMS", "".join(
                f"{resume.digest(data)}  {name}\n" for name, data in self.data.items()))
        return zipfile.ZipFile(buf)

    def test_new_rows_survive_restart_and_originals_cannot_change(self):
        with self.archive() as archive, tempfile.TemporaryDirectory() as root:
            work = Path(root) / "run"
            _, files = resume.inspect_zip(archive, initial=True)
            resume.restore(archive, work, "a", files)
            new = work / resume.ROWS / "2.json"
            new.write_bytes(b"new")
            resume.restore(archive, work, "a", files)
            self.assertEqual(new.read_bytes(), b"new")
            with self.assertRaises(ValueError):
                resume.restore(archive, work, "b", files)
            (new.parent / "1.json").write_bytes(b"changed")
            with self.assertRaises(ValueError):
                resume.restore(archive, work, "a", files)

    def test_reject_unsafe_members_and_changed_runner(self):
        self.data["../escape"] = b""
        with self.archive() as archive, self.assertRaises(ValueError):
            resume.inspect_zip(archive, initial=True)
        self.data.pop("../escape")
        self.data["core_live/runner.py"] = b"changed"
        with self.archive() as archive, self.assertRaises(ValueError):
            resume.inspect_zip(archive, initial=True)

    def test_verified_full_score_required(self):
        self.data["results/verification.json"] = b'{"outcome": "matched"}'
        with self.archive() as archive, self.assertRaises(ValueError):
            resume.full_result(archive)
        self.data[resume.ROWS + "2.json"] = b"{}"
        self.progress.update(state="COMPLETE", completed=2, remaining=0)
        self.progress["overall"]["n"] = 2
        with self.archive() as archive:
            self.assertEqual(resume.full_result(archive)["n"], 2)
        self.data["results/verification.json"] = b'{"outcome": "mismatch"}'
        with self.archive() as archive, self.assertRaises(ValueError):
            resume.full_result(archive)
