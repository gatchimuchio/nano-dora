"""Score completed, sealed runs. This process alone opens the separate targets."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from run_capabilities import sha
from score_core_public import DATASETS, read_jsonl, summarize

PUBLIC = {
    "evalsafe": "evalsafe-public-agreement-6611",
    "when2call": "when2call-filtered-3423",
    "hle": "hle-multichoice-v1.1-canonical-decline-509",
}


def score(path, predictions, targets):
    meta = json.loads(predictions.with_suffix(".manifest.json").read_text(encoding="utf-8"))
    if (meta.get("schema") != "decision-capability-v1" or meta["input_sha256"] != sha(path)
            or meta["output_sha256"] != sha(predictions) or meta["mode"] not in ("impact", "all")):
        raise ValueError("Unsealed or mismatched inference files")
    config = meta.get("configuration", meta["scope"])
    if config not in (meta["scope"], "combined"):
        raise ValueError("Configuration is not valid for this scope")
    inputs, output, answers = map(read_jsonl, (path, predictions, targets))
    seen = set()
    totals, rules = Counter(), defaultdict(Counter)
    all_rows = meta["mode"] == "all"
    correct = 0
    for x, y, t in zip(inputs, output, answers, strict=True):
        uid = x["request_id"]
        if uid in seen or uid != y["request_id"] or uid != t["request_id"]:
            raise ValueError("Identifier, order or population mismatch")
        seen.add(uid)
        n, target = len(x["candidates"]), t["target_index"]
        if type(target) is not int or not 0 <= target < n:
            raise ValueError("Bad target")
        if meta["scope"] == "hle" and (t["decline_index"] != n - 1 or target == n - 1):
            raise ValueError("A decline is not a correct answer")
        off, on, rule = y["off"], y["on"], y["rule"]
        if type(y["adopted"]) is not bool or (not y["adopted"] and off != on):
            raise ValueError("Unapproved change to OFF")
        if y["adopted"] and (not rule or on["state"] != "COMMIT"):
            raise ValueError("Missing adopted rule or answer")
        if off is None:
            if all_rows or on is not None or rule:
                raise ValueError("Missing prediction")
            totals["not_executed_unchanged"] += 1
            continue
        for answer in (off, on):
            idx = answer["selected_index"]
            if answer["state"] == "COMMIT":
                if type(idx) is not int or not 0 <= idx < n:
                    raise ValueError("Bad selection")
            elif answer["state"] not in ("SUSPEND", "FAIL", "ERROR") or idx is not None:
                raise ValueError("Bad state")
        correct += int(on["selected_index"] == target)
        if off["state"] == "ERROR":
            totals["input_errors"] += 1
        if rule:
            a = off["selected_index"] == target
            b = on["selected_index"] == target
            for c in (totals, rules[rule]):
                c.update({"proposed": 1, "adopted": int(y["adopted"]),
                          "adopted_correct": int(b and y["adopted"]),
                          "off_correct_on_proposed": int(a), "on_correct_on_proposed": int(b),
                          "gain": int(b and not a), "regression": int(a and not b),
                          "off_suspended": int(off["state"] == "SUSPEND"),
                          "on_suspended": int(on["state"] == "SUSPEND")})
    if len(seen) != meta["rows"] or not seen:
        raise ValueError("Incomplete run")
    report = {"scope": meta["scope"], "configuration": config, "mode": meta["mode"], "rows": len(seen),
              "targets_sha256": sha(targets), "impact": dict(totals),
              "by_rule": dict(rules), "net_correct": totals["gain"] - totals["regression"]}
    # Keep proposal precision separate from correctness across all input rows.
    # A wrong answer, error, decline or suspension is a counterexample even
    # if some other rows were not executed. Unknown rows cannot prove success.
    missing = totals["not_executed_unchanged"]
    known_misses = len(seen) - missing - correct
    report["local_coverage"] = {
        "denominator": len(seen), "unmeasured": missing, "known_correct": correct,
        "known_noncorrect": known_misses, "max_possible_correct": correct + missing,
        "all_rows_correct": False if known_misses else (True if all_rows else None),
        "adopted_fraction": totals["adopted"] / len(seen),
    }
    # Only summarize a complete public cohort with the repository's own scorer.
    # An impact run has no total accuracy and no Decision Index.
    if all_rows and meta["scope"] in PUBLIC:
        key = PUBLIC[meta["scope"]]
        ref_input, ref_targets, _ = DATASETS[key]
        if sha(path) != sha(ref_input) or sha(targets) != sha(ref_targets):
            raise ValueError("Full scoring requires the corresponding canonical local input files")
        for side in ("off", "on"):
            stats = summarize(key, inputs, answers, {r["request_id"]: r[side] for r in output})
            report[side] = {k: v for k, v in stats.items() if k != "row_results"}
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input", required=True, type=Path)
    cli.add_argument("--predictions", required=True, type=Path)
    cli.add_argument("--targets", required=True, type=Path)
    args = cli.parse_args()
    print(json.dumps(score(args.input, args.predictions, args.targets), indent=2, sort_keys=True))
