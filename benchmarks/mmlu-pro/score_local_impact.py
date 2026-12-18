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
    if len(data["rows"]) != TARGET:
        raise ValueError("Incomplete measurement")
    original = pq.read_table(source, columns=["question", "options", "answer_index", "answer"]).to_pylist()
    totals = Counter()
    rules = defaultdict(Counter)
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
        if r is None:
            continue
        if (type(r["adopted"]) is not bool or not r["rule"]
                or (not r["adopted"] and r["on"] != r["off"])
                or (r["adopted"] and r["on"] is None)
                or r["off_state"] not in ("COMMIT", "SUSPEND", "FAIL")
                or (r["off"] is not None) != (r["off_state"] == "COMMIT")):
            raise ValueError("Unapproved change or invalid terminal state")
        for index in (r["off"], r["on"]):
            if index is not None and (type(index) is not int or not 0 <= index < len(x["options"])):
                raise ValueError("Invalid choice index")
        before, after = r["off"] == key, r["on"] == key
        for c in (totals, rules[r["rule"]]):
            c.update(proposed=1, adopted=int(r["adopted"]), adopted_correct=int(r["adopted"] and after),
                     off_correct_on_proposed=int(before), on_correct_on_proposed=int(after),
                     gain=int(after and not before), regression=int(before and not after),
                     off_suspended=int(r["off_state"] == "SUSPEND"),
                     on_suspended=int(not r["adopted"] and r["off_state"] == "SUSPEND"))
    missing = TARGET - totals["proposed"]
    correct = totals["on_correct_on_proposed"]
    misses = totals["proposed"] - correct
    coverage = {"denominator": TARGET, "unmeasured": missing, "known_correct": correct,
                "known_noncorrect": misses, "max_possible_correct": correct + missing,
                "all_rows_correct": False if misses else None,
                "adopted_fraction": totals["adopted"] / TARGET}
    return {"local_coverage": coverage, "scope": "mmlu-pro", "mode": "impact", "rows": TARGET, "version": data["version"],
            "source_sha256": PARQUET_SHA256, "impact": dict(totals), "by_rule": dict(rules),
            "net_correct": totals["gain"] - totals["regression"]}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--parquet", required=True, type=Path)
    cli.add_argument("--predictions", required=True, type=Path)
    args = cli.parse_args()
    print(json.dumps(score(args.parquet, args.predictions), sort_keys=True, indent=2))
