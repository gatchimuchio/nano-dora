# SPDX-License-Identifier: Apache-2.0
"""Drive the same frozen core and seal its fresh LIVE reference observations."""
import argparse
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
import fcntl
import gzip
import json
import multiprocessing as mp
from pathlib import Path
import time

from science6_trace import (
    DATASET_SHA, SIZE, atomic_write, frozen_identity, json_bytes, must, public_cases,
    read_trace, record_case, sha, trace_path,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--workers", type=int, default=12)
    cli = parser.parse_args()
    folder = cli.folder
    folder.mkdir(mode=0o700, parents=False, exist_ok=True)
    with (folder / "collector.lock").open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        collect(folder, cli.workers)


def collect(folder, workers):
    must(1 <= workers <= 12, "Using the original benchmark's 12-worker maximum")
    started = time.monotonic()
    cases = public_cases()
    header = {
        "dataset_sha256": DATASET_SHA, "requested": SIZE, "shuffle_seed": 0, "workers": workers,
        "identity": {**frozen_identity(), "collector_sha256": sha(Path(__file__).read_bytes())},
    }
    checkpoint = folder / "manifest.json"
    previous = json.loads(checkpoint.read_bytes()) if checkpoint.exists() else None
    if previous is not None:
        must(all(previous.get(k) == v for k, v in header.items()), "LIVE checkpoint identity changed")
    valid = {}
    failures = {}
    if previous is not None:
        failures.update(previous["failures_by_row"])
    no_final_refs = set()
    for index, question, choices in cases:
        if trace_path(folder, index).is_file():
            prior_hash = (previous or {}).get("traces_sha256", {}).get(str(index))
            stored, digest = read_trace(folder, index, question, choices, prior_hash)
            valid[str(index)] = digest
            failures.pop(str(index), None)
            if not stored["final_refs"]:
                no_final_refs.add(index)
    if previous is not None:
        must(set(previous["traces_sha256"]) <= set(valid), "Previously sealed observations are missing")

    def save(state):
        manifest = {
            **header, "state": state, "completed": len(valid), "failures_by_row": failures,
            "no_final_reference_rows": sorted(no_final_refs), "traces_sha256": valid,
            "elapsed_seconds": round((previous or {}).get("elapsed_seconds", 0) + time.monotonic() - started, 3),
        }
        atomic_write(checkpoint, json_bytes(manifest) + b"\n")
        print(json.dumps({k: manifest[k] for k in ("state", "completed", "requested", "elapsed_seconds")}), flush=True)

    if len(valid) == SIZE:
        save("COMPLETED")
        return
    save("RUNNING")
    with ProcessPoolExecutor(max_workers=workers, mp_context=mp.get_context("spawn")) as pool:
        pending = {pool.submit(record_case, *case): case[0] for case in cases if str(case[0]) not in valid}
        while pending:
            ready, _ = wait(pending, timeout=20, return_when=FIRST_COMPLETED)
            for result in ready:
                index = pending.pop(result)
                try:
                    row = result.result()
                    compressed = gzip.compress(json_bytes(row), mtime=0)
                    atomic_write(trace_path(folder, index), compressed)
                    valid[str(index)] = sha(compressed)
                    failures.pop(str(index), None)
                    if not row["final_refs"]:
                        no_final_refs.add(index)
                except Exception as error:
                    failures[str(index)] = type(error).__name__
            if ready:
                save("RUNNING")
    save("COMPLETED" if len(valid) == SIZE and not failures else "EXECUTION_FAILURE")


if __name__ == "__main__":
    main()
