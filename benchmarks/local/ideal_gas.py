# SPDX-License-Identifier: Apache-2.0
"""Time the local Python API on one fixed example, in a fresh Linux process per mode."""

import json
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
from time import perf_counter_ns, process_time_ns

ROOT = Path(__file__).resolve().parents[2]
INPUT = "examples/ideal-gas.jsonl"
WARMUPS, SAMPLES = 5, 31


def measure(science):
    import resource

    sys.path.insert(0, str(ROOT / "python"))
    from nanodora import 判断

    request = json.loads((ROOT / INPUT).read_bytes())
    expected = ("COMMIT", {"ラベル": "B", "本文": "49.2 L"}) if science else ("SUSPEND", None)
    wall_ns, cpu_ns = [], []
    for i in range(WARMUPS + SAMPLES):
        cpu_start = process_time_ns()
        wall_start = perf_counter_ns()
        result = 判断(request, 科学モジュール=science)
        wall_elapsed = perf_counter_ns() - wall_start
        cpu_elapsed = process_time_ns() - cpu_start
        if (result["状態"], result["採用"]) != expected:
            raise RuntimeError(f"Unexpected decision: {result}")
        if i >= WARMUPS:
            wall_ns.append(wall_elapsed)
            cpu_ns.append(cpu_elapsed)
    # Linux reports the process high-water mark in KiB, including startup and warmups.
    peak_kib = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {
        "decision": expected[0],
        "selection": expected[1],
        "median_wall_ms": median(wall_ns) / 1e6,
        "median_cpu_ms": median(cpu_ns) / 1e6,
        "peak_process_rss_mib": peak_kib / 1024,
        "wall_ns": wall_ns,
        "cpu_ns": cpu_ns,
    }


def report():
    from hashlib import sha256
    from importlib.metadata import distribution
    import tomllib

    core = distribution("minidora-notnn")
    origin = json.loads(core.read_text("direct_url.json") or "{}")
    cpu = Path("/proc/cpuinfo").read_text().splitlines()
    return {
        "input": INPUT,
        "input_sha256": sha256((ROOT / INPUT).read_bytes()).hexdigest(),
        "nano_dora_version": tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"],
        "python": platform.python_version(),
        "linux": platform.release(),
        "architecture": platform.machine(),
        "cpu": next((line.partition(":")[2].strip() for line in cpu if line.startswith("model name")), None),
        "minidora_version": core.version,
        "minidora_commit": origin.get("vcs_info", {}).get("commit_id"),
        "warmups_per_mode": WARMUPS,
        "samples_per_mode": SAMPLES,
        "results": {
            mode: json.loads(subprocess.check_output([sys.executable, __file__, mode]))
            for mode in ("core", "science")
        },
    }


if __name__ == "__main__":
    if sys.platform != "linux":
        sys.exit("This benchmark requires Linux for peak RSS measurement.")
    if len(sys.argv) == 1:
        print(json.dumps(report(), indent=2, ensure_ascii=False))
    elif sys.argv[1:] in (["core"], ["science"]):
        print(json.dumps(measure(sys.argv[1] == "science")))
    else:
        sys.exit("Usage: python benchmarks/local/ideal_gas.py")
