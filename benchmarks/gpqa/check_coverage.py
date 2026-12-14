# SPDX-License-Identifier: Apache-2.0
"""Check the R4 → R6 → R8 public summaries without GPQA data or network access.

Only the original private ledgers can establish individual item membership.
See README.md or README.en.md for the two post-review exclusions.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXCLUDED_AFTER_REVIEW = 2  # Fixed project decision, independent of the number correct.


def read_report(filename, state):
    report = json.loads((HERE / filename).read_text(encoding="utf-8"))
    if report["benchmark"] != "GPQA Diamond" or report["state"] != state:
        raise ValueError(f"Unexpected benchmark or run status in {filename}")
    return report


def check(condition, message):
    if not condition:
        raise ValueError(message)


def summarize(r4, r6, r8):
    check(r4["dataset_sha256"] == r6["dataset_sha256"] == r8["dataset_sha256"],
          "Dataset hashes differ")
    check(r4["identity"]["frozen"] == r6["frozen_identity"] == r8["frozen"],
          "Core or input helpers differ")
    check(r4["run_id"] == r6["baseline_run_id"] and
          r4["ledger_sha256"] == r6["baseline_sha256"] and
          r6["ledger_sha256"] == r8["baseline_sha256"], "Baseline chain mismatch")
    check(r4["scope"] == r6["profile"] and r4["scope"]["execution"] == "fresh_direct_e2e",
          "Unexpected reference settings")
    check(r4["identity"]["version"] == "science-6r4" and r6["version"] == "science-6r6",
          "Unexpected revision")
    check(r4["failures"] == r6["execution_failures"] == 0, "Execution failure")
    total = r4["questions"]
    check(total == r4["completed"] == r6["baseline_denominator"] == 198 and
          r4["correct"] == r4["module_enabled_correct"] == r6["baseline_full_score"],
          "R4 baseline counts differ")
    for field in ("questions", "core_correct", "module_enabled_correct",
                  "paired_gain", "paired_regression"):
        check(sum(x[field] for x in r4["by_domain"].values()) == r4[field],
              f"R4 domain totals disagree on {field}")
    check(r4["correct"] - r4["core_correct"] == r4["paired_gain"] - r4["paired_regression"],
          "R4 paired counts differ")

    final = r8["results"]["science-6r8"]
    pending = total
    gains = []
    for name, size, result in (("R4", total, r4), ("R6", r6["measured_denominator"], r6),
                               ("R8", r8["measured_denominator"], final)):
        counts = [result[k] for k in ("correct", "incorrect_answered", "suspended")]
        check(all(type(n) is int and n >= 0 for n in counts), f"Invalid counts in {name}")
        check(size == pending == sum(counts), f"Residual size mismatch at {name}")
        gains.append(result["correct"])
        pending = result["incorrect_answered"] + result["suspended"]

    check(final["suspended"] == EXCLUDED_AFTER_REVIEW, "Review the documented exclusions")
    return gains, total, total - EXCLUDED_AFTER_REVIEW


def main():
    r4 = read_report("2026-12-14-python-science6r4-ALL198-DIRECT-E2E.json", "COMPLETED")
    r6 = read_report("2026-12-14-science6r6-18-DIRECT-E2E.json", "COMPLETED_TARGETED_DIRECT_E2E")
    r8 = read_report("2026-12-14-science6r8-4-LOCAL.json", "COMPLETED_TARGETED_LOCAL")
    gains, total, target = summarize(r4, r6, r8)
    covered = sum(gains)
    print(f"R4 paired run (core / modules): {r4['core_correct']}/{total} -> {gains[0]}/{total}")
    print(f"First correct in R4, R6, R8: {' + '.join(map(str, gains))} = {covered}")
    print(f"Cumulative / original set: {covered}/{total} ({covered / total:.2%})")
    print(f"Cumulative / development scope: {covered}/{target} ({covered / target:.2%})")
    print("Checked public counts and declared hash links only.")


if __name__ == "__main__":
    main()
