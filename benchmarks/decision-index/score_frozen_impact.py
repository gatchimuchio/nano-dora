"""Reconcile a sealed impact run with the original, private core predictions.

Score only after inference. The historical file is read locally. Its exact
bytes, population, inputs and targets are pinned by the published manifests.
Nothing in this file is imported by the reasoning modules.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from run_capabilities import sha
from score_capabilities import PUBLIC, score
from score_core_public import read_jsonl, summarize


def _pins(scope):
    root = Path(__file__).resolve().parent
    if scope == "hle":
        reference = json.loads((root / "hle-core-baseline.json").read_bytes())
        return reference, reference["result_sha256"], reference["population"]["measured"]
    if scope not in {"evalsafe", "when2call"}:
        raise ValueError("No published baseline for this scope")
    report = json.loads((root / "core-public-baseline.json").read_bytes())
    info = report["execution"]
    return report["source_provenance"][scope + "_source"], info["result_sha256"], info["completed"]


def _project(inputs, paired, historical):
    original = {item["request_id"]: item for item in historical}
    if len(original) != len(historical):
        raise ValueError("Duplicate historical prediction")
    off, on = {}, {}
    for item, row in zip(inputs, paired, strict=True):
        key = item["request_id"]
        if key in off or row["request_id"] != key or key not in original:
            raise ValueError("Mismatch in paired and historical populations")
        baseline = original[key]
        if baseline["state"] not in ("COMMIT", "SUSPEND", "FAIL", "ERROR"):
            raise ValueError("Unexpected historical state")
        if row["off"] is None:
            if row["adopted"] or row["rule"] or row["on"] is not None:
                raise ValueError("Missing paired baseline")
        elif any(baseline[k] != row["off"][k] for k in ("state", "selected_index")):
            raise ValueError("Recomputed core prediction differs from recorded prediction")
        if not row["adopted"] and row["on"] != row["off"]:
            raise ValueError("Non-adopted evidence cannot change a result")
        off[key] = baseline
        on[key] = row["on"] if row["adopted"] else baseline
    return off, on


def reconcile(path, predictions, targets, core):
    manifest = predictions.with_suffix(".manifest.json")
    original_hashes = tuple(map(sha, (path, predictions, manifest, targets, core)))
    meta = json.loads(manifest.read_bytes())
    if meta["mode"] != "impact":
        raise ValueError("Use the normal full scorer for fresh complete runs")
    scope = meta["scope"]
    pins, signature, total = _pins(scope)
    if (original_hashes[0], original_hashes[3], original_hashes[4]) != (
            pins["input_sha256"], pins["target_sha256"], signature):
        raise ValueError("Cohort, target file or core result differs from its frozen revision")
    report = score(path, predictions, targets)
    inputs, output, answers, baseline = map(read_jsonl, (path, predictions, targets, core))
    if len(baseline) != total:
        raise ValueError("Incomplete historical core results")
    off, on = _project(inputs, output, baseline)
    name = PUBLIC[scope]
    combined = {}
    for key, cohort in (("off", off), ("on", on)):
        stats = summarize(name, inputs, answers, cohort)
        combined[key] = {k: v for k, v in stats.items() if k != "row_results"}
    if combined["on"]["correct"] - combined["off"]["correct"] != report["net_correct"]:
        raise ValueError("Paired and combined changes disagree")
    if original_hashes != tuple(map(sha, (path, predictions, manifest, targets, core))):
        raise ValueError("An input changed while scoring")
    report["historical_replay"] = {
        "mode": "frozen_core_plus_admissions", "core_sha256": signature,
        "new_predictions_sha256": original_hashes[1],
        "all_rows_correct": combined["on"]["correct"] == len(inputs),
        **combined,
    }
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("input", "predictions", "targets", "core"):
        parser.add_argument("--" + field, required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(reconcile(args.input, args.predictions, args.targets, args.core),
                     sort_keys=True, indent=2))
