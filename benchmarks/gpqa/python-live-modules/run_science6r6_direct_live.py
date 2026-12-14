# SPDX-License-Identifier: Apache-2.0
"""Use the unchanged canonical infer function for a new 198-pair direct run.

Only the question and shuffled candidate text cross into inference. The private
ledger is scored separately after all terminal pairs have been sealed.
"""
import argparse
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from datetime import datetime, timezone
import fcntl
import json
import multiprocessing as mp
import os
from pathlib import Path
import platform
import time
import uuid

import nanodora
from nanodora.scientific import VERSION
from run_modules_live import WORKERS, infer
from science6_trace import (
    DATASET_SHA, LABELS, SIZE, TERMINALS, atomic_write, frozen_identity,
    input_sha, json_bytes, must, public_cases, sha, source_tree,
)

PROFILE = {
    "engine": "Python nanoDora, run_modules_live.infer",
    "execution": "fresh_direct_e2e",
    "paired": "same per-question kernel and final LIVE references",
    "standard_providers": ["Europe PMC", "Crossref", "English Wikipedia"],
    "shuffle_seed": 0,
    "workers": WORKERS,
    "overall_wall_clock_limit": None,
    "cross_question_memory": False,
    "prior_run_reuse": False,
    "preacquisition": False,
    "reference_replay": False,
    "external_ai": False,
    "answers_released_to_inference": False,
}


def now():
    return datetime.now(timezone.utc).isoformat()


def runtime_identity():
    return {
        "version": VERSION,
        "source_sha256": source_tree(nanodora),
        "frozen": frozen_identity(),
        "e2e_orchestration_sha256": sha(Path(__file__).read_bytes()),
        "python": platform.python_version(),
        "os": platform.system(),
        "hash_seed": os.environ.get("PYTHONHASHSEED"),
    }


def worker_init(expected):
    must(runtime_identity() == expected, "Worker has a different pinned runtime")


def publish(path, immutable, rows, errors, attempts, starts, base, state):
    snapshot = {
        **immutable,
        "state": state,
        "completed": len(rows),
        "requested": SIZE,
        "wall_seconds": round(base + time.monotonic() - starts, 3),
        "last_checkpoint_utc": now(),
        "terminal_counts": dict(Counter(r["status"] for r in rows.values())),
        "failures_by_row": {str(i): n for i, n in sorted(errors.items())},
        "attempts_by_row": {str(i): n for i, n in sorted(attempts.items())},
        "rows": [rows[i] for i in sorted(rows)],
    }
    atomic_write(path, json_bytes(snapshot) + b"\n")
    print(json.dumps({
        "state": state, "completed": len(rows), "requested": SIZE,
        "rows_with_final_references": sum(row["final_refs"] > 0 for row in rows.values()),
        "failures": len(errors), "wall_seconds": snapshot["wall_seconds"],
    }), flush=True)


def validate_row(row):
    for prefix in ("", "off_"):
        status, choice = row[prefix + "status"], row[prefix + "choice"]
        must(status in TERMINALS and (choice in tuple(LABELS)) == (status == "COMMIT")
             and (status == "COMMIT" or choice is None), "Unsuccessful direct E2E terminal")
    must(row["module_fired"] == bool(row["module_law"]), "Unattributed module flag")
    must(row["module_fired"] or (row["status"], row["choice"]) == (row["off_status"], row["off_choice"]),
         "Unattributed module effect")
    for k in ("initial_refs", "final_refs", "full_question_queries_blocked"):
        must(type(row[k]) is int and row[k] >= 0, "Invalid observation counter")
    for k in ("live_queries", "provider_status"):
        must(isinstance(row[k], dict) and all(type(n) is int and n >= 0 for n in row[k].values()),
             "Invalid provider counters")
    must(sum(row["live_queries"].values()) + row["full_question_queries_blocked"] > 0,
         "No evidence of a fresh LIVE acquisition attempt")


def direct(root, resume):
    identity = runtime_identity()
    must(identity["hash_seed"] == "0", "PYTHONHASHSEED=0 required")
    must(identity["version"] == "science-6r6", "Expected pinned science-6r6")
    must(WORKERS == 12, "Benchmark worker count changed")
    items = public_cases()
    inputs = {i: input_sha(q, c) for i, q, c in items}
    must(set(inputs) == set(range(SIZE)), "Unexpected dataset ordering")
    ledger = root / "direct-verdict.private.json"
    base, starts = 0., time.monotonic()
    immutable = {
       "dataset_sha256": DATASET_SHA, "scope": PROFILE, "identity": identity,
       "run_id": uuid.uuid4().hex, "started_utc": now(),
    }
    rows, errors, attempts = {}, {}, {}
    if resume:
        previous = json.loads(ledger.read_bytes())
        must(all(previous[k] == immutable[k] for k in ("dataset_sha256", "scope", "identity")),
             "Resume requires the exact same evaluation inputs and pinned runtime")
        must(previous["state"] in {"RUNNING", "EXECUTION_FAILURE"}, "Run already sealed")
        immutable.update({k: previous[k] for k in ("run_id", "started_utc")})
        base = previous["wall_seconds"]
        for row in previous["rows"]:
            i = row["index"]
            must(i in inputs and i not in rows and row["input_sha256"] == inputs[i]
                 and row["run_id"] == immutable["run_id"], "Invalid resumed row lineage")
            validate_row(row)
            rows[i] = row
        must(len(rows) == previous["completed"], "Incomplete resume coverage")
        errors = {int(i): msg for i, msg in previous["failures_by_row"].items()}
        attempts = {int(i): n for i, n in previous["attempts_by_row"].items()}
        must(not (errors.keys() & rows.keys()) and set(errors) <= set(inputs) and set(attempts) <= set(inputs)
             and set(rows) <= set(attempts) and all(type(n) is int and n > 0 for n in attempts.values()),
             "Invalid resumed attempt lineage")
    else:
        must(not ledger.exists(), "Refusing to use an existing run ledger")

    def checkpoint(state):
        publish(ledger, immutable, rows, errors, attempts, starts, base, state)

    checkpoint("RUNNING")
    if len(rows) < SIZE:
        with ProcessPoolExecutor(max_workers=WORKERS, mp_context=mp.get_context("spawn"),
                                 initializer=worker_init, initargs=(identity,)) as pool:
            queued = {}
            for i, q, c in items:
                if i not in rows:
                    queued[pool.submit(infer, q, c)] = i
                    attempts[i] = attempts.get(i, 0) + 1
            while queued:
                ready, _ = wait(queued, timeout=20, return_when=FIRST_COMPLETED)
                for future in ready:
                    i = queued.pop(future)
                    try:
                        row = future.result()
                        validate_row(row)
                        rows[i] = {**row, "index": i, "input_sha256": inputs[i], "run_id": immutable["run_id"]}
                        errors.pop(i, None)
                    except Exception as exc:
                        errors[i] = type(exc).__name__
                if ready:
                    checkpoint("RUNNING")
    must(runtime_identity() == identity, "Pinned runtime changed during run")
    checkpoint("SEALED_UNSCORED" if len(rows) == SIZE and not errors else "EXECUTION_FAILURE")
    return 0 if len(rows) == SIZE and not errors else 2


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run-root", required=True, type=Path)
    p.add_argument("--frozen-python-root", required=True, type=Path)
    p.add_argument("--resume", action="store_true")
    args = p.parse_args()
    must(Path(nanodora.__file__).resolve().parent.parent == args.frozen_python_root.resolve(),
         "PYTHONPATH does not point to the requested pinned package")
    root = args.run_root.resolve()
    if not args.resume:
        root.mkdir(mode=0o700)
    must(root.is_dir(), "Resume directory does not exist")
    fd = os.open(root / "direct-live.lock", os.O_CREAT | os.O_RDWR, 0o600)
    with os.fdopen(fd, "r+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return direct(root, args.resume)


if __name__ == "__main__":
    raise SystemExit(main())
