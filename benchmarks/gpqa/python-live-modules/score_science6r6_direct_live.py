# SPDX-License-Identifier: Apache-2.0
"""Score only a complete direct E2E cohort after it is sealed."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import random

from score_science6_live import DATASET_SHA, LABELS, SIZE, read_key, verify

ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hash_object(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def input_hashes():
    # Reconstruct the canonical blind input ordering without printing it.
    data = ROOT / "diamond.csv"
    verify(digest(data) == DATASET_SHA, "Input dataset mismatch")
    rng = random.Random(0)
    with data.open(encoding="utf-8-sig", newline="") as f:
        hashes = []
        for row in csv.DictReader(f):
            candidates = [row[f"Incorrect Answer {i}"] for i in (1, 2, 3)] + [row["Correct Answer"]]
            rng.shuffle(candidates)
            hashes.append(hash_object([row["Question"], candidates]))
    verify(len(hashes) == SIZE, "Input count mismatch")
    return hashes


def score(raw):
    data = json.loads(raw)
    verify(data["state"] == "SEALED_UNSCORED" and not data["failures_by_row"]
           and data["requested"] == data["completed"] == SIZE
           and data["dataset_sha256"] == DATASET_SHA, "Not a whole sealed fresh direct cohort")
    scope, identity = data["scope"], data["identity"]
    verify(identity["version"] == "science-6r6" and identity["hash_seed"] == "0"
           and identity["e2e_orchestration_sha256"] == digest(ROOT / "run_science6r6_direct_live.py")
           and identity["frozen"]["baseline_runner_source_sha256"] == digest(ROOT / "run_modules_live.py")
           and identity["frozen"]["transport_source_sha256"] == digest(ROOT / "live_transport_backoff.py"),
           "Original direct runtime identity mismatch")
    verify(scope["execution"] == "fresh_direct_e2e" and scope["workers"] == 12
           and scope["shuffle_seed"] == 0 and scope["overall_wall_clock_limit"] is None
           and not any(scope[k] for k in (
                "prior_run_reuse", "preacquisition", "reference_replay", "external_ai",
                "answers_released_to_inference", "cross_question_memory",
           )), "Unexpected direct measurement conditions")
    rows = data["rows"]
    verify([row["index"] for row in rows] == list(range(SIZE)), "Incomplete/direct row duplication")
    verify(set(data["attempts_by_row"]) == {str(i) for i in range(SIZE)}
           and all(type(n) is int and n > 0 for n in data["attempts_by_row"].values()), "Incomplete execution history")
    keys = read_key()
    total, status, off_status, domains, laws, provider, queries = (
        Counter(), Counter(), Counter(), {}, Counter(), Counter(), Counter()
    )
    for row, (key, domain), input_hash in zip(rows, keys, input_hashes(), strict=True):
        verify(row["run_id"] == data["run_id"] and row["input_sha256"] == input_hash,
               "Stale or unbound benchmark verdict")
        for prefix in ("","off_"):
            terminal, candidate = row[prefix + "status"], row[prefix + "choice"]
            verify(terminal in {"COMMIT","SUSPEND"} and (
                           candidate in LABELS if terminal == "COMMIT" else candidate is None
                   ), "Unexpected direct terminal")
        verify(row["module_fired"] == bool(row["module_law"])
               and (row["module_fired"] or (row["status"], row["choice"]) == (row["off_status"], row["off_choice"])),
               "Unattributed change to the paired decisions")
        verify(sum(row["live_queries"].values()) + row["full_question_queries_blocked"] > 0,
               "Missing fresh LIVE attempt record")
        on, off = key == row["choice"], key == row["off_choice"]
        for dst in (total, domains.setdefault(domain, Counter())):
            dst["questions"] += 1
            dst["core_correct"] += off
            dst["module_enabled_correct"] += on
            dst["paired_gain"] += on and not off
            dst["paired_regression"] += off and not on
            dst["module_fired"] += row["module_fired"]
            dst["module_fired_correct"] += row["module_fired"] and on
            dst["rows_with_final_references"] += row["final_refs"] > 0
            dst["full_question_queries_blocked"] += row["full_question_queries_blocked"]
        status[row["status"]] += 1
        off_status[row["off_status"]] += 1
        provider.update(row["provider_status"])
        queries.update(row["live_queries"])
        if row["module_fired"]:
            laws[row["module_law"]] += 1
    verify(dict(status) == data["terminal_counts"], "Artifact count mismatch")
    on, off = total["module_enabled_correct"], total["core_correct"]
    verify(on - off == total["paired_gain"] - total["paired_regression"], "Paired score arithmetic mismatch")
    return {
        "state": "COMPLETED", "benchmark": "GPQA Diamond",
        "dataset_sha256": DATASET_SHA, "identity": identity, "scope": scope,
        "run_id": data["run_id"], "started_utc": data["started_utc"],
        "wall_seconds": data["wall_seconds"], "completed": SIZE, "requested": SIZE,
        "direct_e2e_pairs": SIZE, "fresh_live_pairs": SIZE, "reused_prior_runs": 0,
        "separate_acquisition_rows": 0, "replayed_rows": 0, "failures": 0,
        "retried_rows": sum(n > 1 for n in data["attempts_by_row"].values()),
        "off_correct": off, "correct": on, "accuracy_percent_all": 100 * on / SIZE,
        "unresolved_target_shortfall": SIZE - on, "target_198_correct_reached": on == SIZE,
        "answered": status["COMMIT"], "incorrect_answered": status["COMMIT"] - on,
        "suspended": status["SUSPEND"], "off_answered": off_status["COMMIT"],
        "off_incorrect_answered": off_status["COMMIT"] - off, "off_suspended": off_status["SUSPEND"],
        **total,
        "by_domain": domains, "provider_status": provider, "live_queries": queries,
        "adopted_module_laws": laws, "ledger_sha256": hashlib.sha256(raw).hexdigest(),
        "source_tree_sha256": hash_object(identity["source_sha256"]),
        "scorer_sha256": digest(Path(__file__)),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger", type=Path)
    p.add_argument("report", type=Path)
    args = p.parse_args()
    verify(not args.report.exists(), "Refusing to overwrite a completed score report")
    result = score(args.ledger.read_bytes())
    pending = args.report.with_suffix(".pending")
    with pending.open("x", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
    pending.replace(args.report)
    print(json.dumps({k: result[k] for k in (
        "state", "completed", "off_correct", "correct", "accuracy_percent_all",
        "target_198_correct_reached", "failures", "by_domain",
    )}, ensure_ascii=False))


if __name__ == "__main__":
    main()
