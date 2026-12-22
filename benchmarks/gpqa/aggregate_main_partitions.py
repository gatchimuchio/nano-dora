# SPDX-License-Identifier: Apache-2.0
"""Join aggregate-only, fresh partitions of one official GPQA Main workflow.

This file never reads questions, choices, keys, predictions, or individual
correctness. Each worker scores its own disjoint partition independently.
Only complete, matching partitions can produce a full-cohort score.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import re

TOTAL = 448
PARTITIONS = 4
SIZE = TOTAL // PARTITIONS
DATASET = "acdeeac8f622267f2cd727d7d474202ea08dec80f7d3c3593b3ef8644f19b8e3"
DIAMOND = "41d1213cd7a4998605a26c2798500652572007161b3a92817ba46b35befcd305"
FIELDS = frozenset(("completed", "correct", "core_correct", "answered",
                    "suspended", "paired_gain", "paired_regression", "with_final_references"))
IDENTITY = ("module_version", "workers", "shuffle_seed", "execution",
            "public_entrypoint", "cpu_only", "external_ai", "prior_run_reuse",
            "dataset_sha256", "diamond_dataset_sha256", "source_commit",
            "run_id", "run_attempt", "input_sha256", "source_files_sha256")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def validate(condition, message):
    if not condition:
        raise ValueError(message)


def is_digest(value):
    return isinstance(value, str) and bool(re.fullmatch(r"[0-9a-f]{64}", value))


def nonnegative_integer(value):
    return type(value) is int and value >= 0


def checked_counts(data, *, totals=False):
    validate(isinstance(data, dict) and all(isinstance(k, str) and nonnegative_integer(v)
                                           for k, v in data.items()), "Malformed aggregate counters")
    out = Counter(data)
    if totals:
        validate(set(out) <= FIELDS and (not out["completed"] or set(out) == FIELDS), "Unexpected score fields")
        n = out["completed"]
        validate(out["answered"] + out["suspended"] == n and out["correct"] <= out["answered"]
                 and out["core_correct"] <= n and out["with_final_references"] <= n
                 and out["paired_gain"] <= out["correct"] and out["paired_regression"] <= out["core_correct"]
                 and out["correct"] - out["core_correct"] == out["paired_gain"] - out["paired_regression"],
                 "Score counter invariants failed")
    return out


def group_counts(data, total):
    validate(isinstance(data, dict) and all(isinstance(k, str) for k in data), "Malformed grouped aggregates")
    groups = {k: checked_counts(v, totals=True) for k, v in data.items()}
    sums = Counter()
    for counts in groups.values():
        sums.update(counts)
    validate(all(sums[k] == total[k] for k in FIELDS), "Grouped counts disagree")
    return groups


def combine(reports, *, source_commit, run_id, run_attempt):
    validate(isinstance(source_commit, str) and bool(re.fullmatch(r"[0-9a-f]{40}", source_commit)),
             "Invalid commit identity")
    validate(bool(reports) and len(reports) <= PARTITIONS, "No usable partition reports")
    first = reports[0]
    reference = {k: first[k] for k in IDENTITY}
    validate(reference["execution"] == "fresh_direct_e2e"
             and reference["public_entrypoint"] == "nanodora.判断" and reference["cpu_only"] is True
             and reference["external_ai"] is False and reference["prior_run_reuse"] is False
             and reference["shuffle_seed"] == 0 and reference["workers"] == 12
             and reference["dataset_sha256"] == DATASET and reference["diamond_dataset_sha256"] == DIAMOND
             and reference["source_commit"] == source_commit and str(reference["run_id"]) == str(run_id)
             and str(reference["run_attempt"]) == str(run_attempt), "Unexpected execution lineage")
    validate(isinstance(reference["module_version"], str) and reference["module_version"].startswith("science-")
             and is_digest(reference["input_sha256"]), "Invalid source or input identity")
    files = reference["source_files_sha256"]
    validate(isinstance(files, dict) and bool(files) and all(isinstance(k, str) and is_digest(v)
                                                           for k, v in files.items()), "Invalid sealed source hashes")
    seen = {}
    totals = Counter()
    domains = defaultdict(Counter)
    cohorts = defaultdict(Counter)
    counters = {k: Counter() for k in ("provider_status", "live_queries", "adopted_module_laws")}
    for r in reports:
        validate(r["benchmark"] == "GPQA Main" and r["requested"] == TOTAL
                 and r["segment_count"] == PARTITIONS and r["segment_requested"] == SIZE,
                 "Wrong official partition scope")
        validate(all(r[k] == reference[k] for k in IDENTITY), "Source, input or execution identity mismatch")
        i = r["segment"]
        validate(type(i) is int and 0 <= i < PARTITIONS and i not in seen, "Duplicate or invalid partition")
        expected = digest(list(range(i, TOTAL, PARTITIONS)))
        validate(r["expected_index_sha256"] == expected and is_digest(r["completed_index_sha256"])
                 and is_digest(r["ledger_sha256"]), "Invalid partition coverage or ledger digest")
        completed, failures = r["completed"], r["failures"]
        validate(nonnegative_integer(completed) and nonnegative_integer(failures)
                 and completed + failures <= SIZE, "Invalid completion counts")
        validate(r["state"] in ("COMPLETED", "INCOMPLETE"), "Invalid partition state")
        if r["state"] == "COMPLETED":
            validate(completed == SIZE and failures == 0 and r["completed_index_sha256"] == expected,
                     "Partition cannot be considered complete")
        score = checked_counts(r["totals"], totals=True)
        validate(all(nonnegative_integer(r[k]) and r[k] == score[k]
                     for k in ("completed", "correct", "core_correct")), "Score totals disagree")
        for k, d in group_counts(r["by_domain"], score).items():
            domains[k].update(d)
        for k, d in group_counts(r["by_cohort"], score).items():
            validate(k in ("diamond-members", "main-non-diamond"), "Unexpected cohort category")
            cohorts[k].update(d)
        for k in counters:
            counters[k].update(checked_counts(r[k]))
        totals.update(score)
        elapsed = r["wall_seconds"]
        validate(type(elapsed) in (int, float) and math.isfinite(elapsed) and elapsed >= 0,
                 "Invalid execution duration")
        seen[i] = {k: r[k] for k in ("state", "completed", "failures", "wall_seconds", "ledger_sha256",
                                     "expected_index_sha256", "completed_index_sha256")}
    complete = len(seen) == PARTITIONS and all(r["state"] == "COMPLETED" for r in seen.values())
    if complete:
        validate(totals["completed"] == TOTAL and cohorts["diamond-members"]["completed"] == 198
                 and cohorts["main-non-diamond"]["completed"] == 250, "Full-cohort counts disagree")
    manifest = [{"segment": i, **seen[i]} for i in sorted(seen)]
    return dict(benchmark="GPQA Main", state="COMPLETED" if complete else "INCOMPLETE",
                requested=TOTAL, completed=totals["completed"], correct=totals["correct"],
                core_correct=totals["core_correct"],
                accuracy_percent=100 * totals["correct"] / TOTAL if complete else None,
                target_448_correct_reached=bool(complete and totals["correct"] == TOTAL),
                **reference, ledger_sha256=digest(manifest),
                ledger_digest_kind="sha256_of_ordered_partition_manifest",
                partition_count=PARTITIONS, partition_scheme="index_modulo_4_serial_fresh",
                partition_manifest=manifest,
                failures=sum(r["failures"] for r in manifest),
                wall_seconds=round(sum(r["wall_seconds"] for r in manifest), 3),
                totals=dict(totals), by_domain={k: dict(v) for k, v in domains.items()},
                by_cohort={k: dict(v) for k, v in cohorts.items()},
                **{k: dict(v) for k, v in counters.items()})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--reports", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--source-commit", required=True)
    p.add_argument("--run-id", required=True)
    p.add_argument("--run-attempt", required=True)
    a = p.parse_args()
    paths = sorted(a.reports.rglob("report.json"))
    reports = [json.loads(path.read_bytes()) for path in paths]
    result = combine(reports, source_commit=a.source_commit, run_id=a.run_id, run_attempt=a.run_attempt)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, sort_keys=True, indent=2)
    print(json.dumps({k: result[k] for k in ("state", "requested", "completed", "correct",
                                            "accuracy_percent", "target_448_correct_reached",
                                            "failures", "source_commit", "ledger_sha256")}, sort_keys=True))


if __name__ == "__main__":
    main()
