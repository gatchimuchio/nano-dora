# SPDX-License-Identifier: Apache-2.0
"""Score frozen paired terminal verdicts. Only this process produces answer comparisons."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import os
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parent
DATASET_SHA = "41d1213cd7a4998605a26c2798500652572007161b3a92817ba46b35befcd305"
SIZE = 198
LABELS = tuple("ABCD")


def verify(ok, message):
    if not ok:
        raise ValueError(message)


def read_key():
    file = ROOT / "diamond.csv"
    verify(hashlib.sha256(file.read_bytes()).hexdigest() == DATASET_SHA, "Dataset changed")
    rng = random.Random(0)
    with file.open(encoding="utf-8-sig", newline="") as source:
        keys = []
        for input in csv.DictReader(source):
            correct = input["Correct Answer"]
            options = [input[f"Incorrect Answer {n}"] for n in (1,2,3)] + [correct]
            rng.shuffle(options)
            keys.append((LABELS[options.index(correct)], input["High-level domain"]))
    verify(len(keys) == SIZE, "Gold count mismatch")
    return keys


def score(verdict_bytes, acquisition_bytes):
    verdict = json.loads(verdict_bytes)
    acquired = json.loads(acquisition_bytes)
    verify(
        hashlib.sha256(acquisition_bytes).hexdigest() == verdict["acquisition_manifest_sha256"]
        and acquired["state"] == "COMPLETED" and acquired["dataset_sha256"] == DATASET_SHA
        and not acquired["failures_by_row"],
        "Fresh LIVE manifest mismatch",
    )
    verify(verdict["state"] == "REPLAYED_UNSCORED" and all(verdict[k] == SIZE for k in
        ("requested", "completed", "fresh_live_pairs", "off_replay_equal")) and verdict["reused_prior_runs"] == 0,
        "Verdicts are not the complete fresh LIVE pair",
    )
    keys = read_key()
    verify([r["index"] for r in verdict["rows"]] == list(range(SIZE)), "Incorrect case coverage")
    groups = {}
    status, off_status, totals, laws, providers, queries = (Counter() for _ in range(6))
    for row, (correct, domain) in zip(verdict["rows"], keys, strict=True):
        verify(
            row["observation_sha256"] == acquired["traces_sha256"][str(row["index"])]
            and row["module_version"] == verdict["identity"]["version"],
            "Verdict is not tied to the current pinned run",
        )
        for role in ("", "off_"):
            terminal, choice = row[role+"status"], row[role+"choice"]
            verify(terminal in {"SUSPEND","COMMIT"} and (choice in LABELS) == (terminal=="COMMIT"), "Invalid terminal output")
        verify(row["module_fired"] or ((row["choice"], row["status"]) == (row["off_choice"],row["off_status"])),
               "Unattributed module effect")
        status[row["status"]] += 1
        off_status[row["off_status"]] += 1
        providers.update(row["provider_status"])
        queries.update(row["live_queries"])
        off, on = row["off_choice"] == correct, row["choice"] == correct
        group = groups.setdefault(domain, Counter())
        for counts in (group, totals):
            counts["questions"] += 1
            counts["core_correct"] += off
            counts["module_enabled_correct"] += on
            counts["paired_gain"] += on and not off
            counts["paired_regression"] += off and not on
            counts["module_fired"] += row["module_fired"]
            counts["module_fired_correct"] += row["module_fired"] and on
            counts["rows_with_final_references"] += row["final_refs"] > 0
            counts["full_question_queries_blocked"] += row["full_question_queries_blocked"]
        if row["module_fired"]:
            verify(bool(row["module_law"]), "Missing adopted proof law")
            laws[row["module_law"]] += 1
    verify(SIZE-len(acquired["no_final_reference_rows"]) == totals["rows_with_final_references"],
           "Fresh final-reference coverage mismatch")
    off, on = totals["core_correct"], totals["module_enabled_correct"]
    verify(off + totals["paired_gain"] - totals["paired_regression"] == on, "Aggregate verdict arithmetic mismatch")
    return {
        **{k: v for k, v in verdict.items() if k != "rows"}, **totals,
        "state": "COMPLETED", "dataset_sha256": DATASET_SHA,
        "off_correct": off, "correct": on, "target_198_correct_reached": on == SIZE,
        "core_accuracy_percent": 100*off/SIZE, "accuracy_percent_all": 100*on/SIZE,
        "unresolved_target_shortfall": SIZE-on,
        "answered": status["COMMIT"], "suspended": status["SUSPEND"], "failures": 0,
        "incorrect_answered": status["COMMIT"]-on, "off_answered": off_status["COMMIT"],
        "off_suspended": off_status["SUSPEND"], "off_incorrect_answered": off_status["COMMIT"]-off,
        "by_domain": groups, "provider_status": providers, "live_queries": queries,
        "adopted_module_laws": laws, "verdict_sha256": hashlib.sha256(verdict_bytes).hexdigest(),
        "scorer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("verdict", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("summary", type=Path)
    args = parser.parse_args()
    report = score(args.verdict.read_bytes(), args.manifest.read_bytes())
    pending = args.summary.with_suffix(".tmp")
    verify(not args.summary.exists(), "Refusing to overwrite an existing score report")
    pending.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(pending, args.summary)
    print(json.dumps({k: report[k] for k in ("state","completed","off_correct","correct","failures")}))


if __name__ == "__main__":
    main()
