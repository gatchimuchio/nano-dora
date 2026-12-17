import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))

from run_core_public import available_worker_count


class DecisionIndexWorkerSelectionTest(unittest.TestCase):
    def test_uses_process_affinity_instead_of_larger_host_cpu_count(self):
        with patch("run_core_public.os.cpu_count", return_value=64), patch(
            "run_core_public.os.process_cpu_count", create=True, return_value=None
        ), patch(
            "run_core_public.os.sched_getaffinity", create=True, return_value={2, 4, 6}
        ), patch("run_core_public.Path.read_text", autospec=True, side_effect=OSError):
            self.assertEqual(available_worker_count(), 3)

    def test_caps_affinity_count_by_cgroup_cpu_quota(self):
        def read_cgroup_file(path, *args, **kwargs):
            if path.as_posix() == "/sys/fs/cgroup/cpu.max":
                return "150000 100000"
            raise FileNotFoundError

        with patch("run_core_public.os.cpu_count", return_value=64), patch(
            "run_core_public.os.process_cpu_count", create=True, return_value=None
        ), patch(
            "run_core_public.os.sched_getaffinity", create=True, return_value=set(range(64))
        ), patch(
            "run_core_public.Path.read_text", autospec=True, side_effect=read_cgroup_file
        ):
            self.assertEqual(available_worker_count(), 2)


if __name__ == "__main__":
    unittest.main()
