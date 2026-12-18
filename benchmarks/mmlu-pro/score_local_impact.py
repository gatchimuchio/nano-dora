"""Score a local impact scan against the pinned source, after inference exits."""
from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
import argparse
import json
from pathlib import Path

from prepare_module_inputs import PARQUET_SHA256, TARGET


def score(source, predictions):
    import pyarrow.parquet as pq

    if sha256(source.read_bytes()).hexdigest() != PARQUET_SHA256:
        raise ValueError("Wrong source revision")
    data = json.loads(predictions.read_bytes())
    original = pq.read_table(source, columns=["question", "options", "answer_index", "answer"]).to_pylist()
    return summarize(original, data)


def summarize(original, data):
    mode = data.get("mode", "impact")
    if mode not in {"impact", "all_rows"} or len(original) != TARGET or len(data["rows"]) != TARGET:
        raise ValueError("Unknown mode or incomplete measurement")
    full = mode == "all_rows"
    totals = Counter()
    rules = defaultdict(Counter)
    unchanged = Counter()
    off_states, on_states = Counter(), Counter()
    for x, row in zip(original, data["rows"], strict=True):
        digest = sha256(json.dumps([x["question"], x["options"]], ensure_ascii=False,
                                    separators=(",", ":")).encode()).hexdigest()
        if row["digest"] != digest:
            raise ValueError("Changed question, choices or order")
        key = x["answer_index"]
        if (type(key) is not int or not 0 <= key < len(x["options"])
                or x["answer"] != chr(65 + key)):
            raise ValueError("Inconsistent reference")
        r = row["pair"]
        fields = {"digest", "pair", "baseline"} if full and r is None else {"digest", "pair"}
        if set(row) != fields:
            raise ValueError("Missing or conflicting baseline")
        if r is None and not full:
            continue
        prior = row["baseline"] if r is None else r
        if (not isinstance(prior, dict) or not {"off_state", "off"} <= prior.keys()
                or (r is None and set(prior) != {"off_state", "off"})
                or prior["off_state"] not in ("COMMIT", "SUSPEND", "FAIL")
                or (prior["off"] is not None) != (prior["off_state"] == "COMMIT")
                or prior["off"] is not None and (type(prior["off"]) is not int
                                                 or not 0 <= prior["off"] < len(x["options"]))):
            raise ValueError("Invalid core result")
        off_states[prior["off_state"]] += 1
        if r is None:
            unchanged.update(rows=1, correct=int(prior["off"] == key))
            on_states[prior["off_state"]] += 1
            continue
        if (type(r["adopted"]) is not bool or not r["rule"]
                or (not r["adopted"] and r["on"] != r["off"])
                or (r["adopted"] and r["on"] is None)):
            raise ValueError("Unapproved change or invalid terminal state")
        if r["on"] is not None and (type(r["on"]) is not int or not 0 <= r["on"] < len(x["options"])):
            raise ValueError("Invalid choice index")
        on_states["COMMIT" if r["adopted"] else prior["off_state"]] += 1
        before, after = r["off"] == key, r["on"] == key
        for c in (totals, rules[r["rule"]]):
            c.update(proposed=1, adopted=int(r["adopted"]), adopted_correct=int(r["adopted"] and after),
                     off_correct_on_proposed=int(before), on_correct_on_proposed=int(after),
                     gain=int(after and not before), regression=int(before and not after),
                     off_suspended=int(r["off_state"] == "SUSPEND"),
                     on_suspended=int(not r["adopted"] and r["off_state"] == "SUSPEND"))
    missing = TARGET - totals["proposed"] - unchanged["rows"]
    correct = totals["on_correct_on_proposed"] + unchanged["correct"]
    misses = TARGET - missing - correct
    coverage = {"denominator": TARGET, "unmeasured": missing, "known_correct": correct,
                "known_noncorrect": misses, "max_possible_correct": correct + missing,
                "all_rows_correct": not misses if full else (False if misses else None),
                "adopted_fraction": totals["adopted"] / TARGET}
    report = {"local_coverage": coverage, "scope": "mmlu-pro", "mode": mode, "rows": TARGET, "version": data["version"],
            "source_sha256": PARQUET_SHA256, "impact": dict(totals), "by_rule": dict(rules),
            "net_correct": totals["gain"] - totals["regression"]}
    if full:
        before = totals["off_correct_on_proposed"] + unchanged["correct"]
        for side, n, states in (("off", before, off_states), ("on", correct, on_states)):
            report[side] = {"correct": n, "accuracy": n / TARGET, "state_counts": dict(states),
                            "wrong_answers": states["COMMIT"] - n, "unanswered": TARGET - states["COMMIT"]}
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--parquet", required=True, type=Path)
    cli.add_argument("--predictions", required=True, type=Path)
    args = cli.parse_args()
    print(json.dumps(score(args.parquet, args.predictions), sort_keys=True, indent=2))
