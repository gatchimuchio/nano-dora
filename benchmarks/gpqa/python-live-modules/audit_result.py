# SPDX-License-Identifier: Apache-2.0
"""Verify a completed paired GPQA run, then report aggregate data only."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

DATASET = "41d1213cd7a4998605a26c2798500652572007161b3a92817ba46b35befcd305"
FROZEN_CORE = "MINIDORA-BETA fe5822de63644bdaea9208a98046f71684dffae2"


def require(condition, description):
    if not condition:
        raise ValueError(description)


def audit(result, module):
    require(result["state"] == "COMPLETED" and result["requested"] == result["completed"] == 198,
            "Full 198-question run required")
    require(result["not_returned"] == result["failures"] == 0, "Missing output or execution failure")
    scope = result["scope"]
    require(result["dataset_sha256"] == DATASET and scope["frozen_core"] == FROZEN_CORE,
            "Dataset or frozen core pin mismatch")
    require(result["module_source_sha256"] == sha256(module.read_bytes()).hexdigest(), "Module hash mismatch")
    require(scope["overall_wall_clock_limit"] is None and not scope["external_ai"], "Wrong execution boundary")
    rows = result["rows"]
    require(sorted(row["index"] for row in rows) == list(range(198)), "Duplicate or missing question index")
    on = Counter(row["status"] for row in rows)
    off = Counter(row["off_status"] for row in rows)
    require(set(on) <= {"COMMIT", "SUSPEND"} and set(off) <= {"COMMIT", "SUSPEND"}, "Failed terminal states")
    for row in rows:
        require(not row["correct"] or row["status"] == "COMMIT", "Correct ON without a decision")
        require(not row["off_correct"] or row["off_status"] == "COMMIT", "Correct OFF without a decision")
        require(row["module_fired"] == bool(row["module_law"]), "Law and fire count differ")
        if not row["module_fired"]:
            require(row["off_correct"] == row["correct"] and row["off_status"] == row["status"],
                    "Unattributed outcome difference")
    computed = {
        "correct": sum(row["correct"] for row in rows),
        "answered": on["COMMIT"], "suspended": on["SUSPEND"],
        "off_correct": sum(row["off_correct"] for row in rows),
        "off_answered": off["COMMIT"],
        "paired_gain": sum(not row["off_correct"] and row["correct"] for row in rows),
        "paired_regression": sum(row["off_correct"] and not row["correct"] for row in rows),
        "module_fired": sum(row["module_fired"] for row in rows),
        "module_fired_correct": sum(row["module_fired"] and row["correct"] for row in rows),
        "rows_with_final_references": sum(row["final_refs"] > 0 for row in rows),
    }
    computed["incorrect_answered"] = computed["answered"] - computed["correct"]
    computed["accuracy_percent_all"] = 100 * computed["correct"] / 198
    for name, value in computed.items():
        require(result[name] == value, f"Summary mismatch for {name}")
    for key in ("live_queries", "provider_status"):
        totals = Counter()
        for row in rows:
            totals.update(row.get(key, {}))
        require(dict(totals) == result[key], f"Summary mismatch for {key}")
    return {key: value for key, value in result.items() if key != "rows"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("module", type=Path, help="Source scientific.py used by the run")
    args = parser.parse_args()
    print(json.dumps(audit(json.loads(args.ledger.read_bytes()), args.module), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
