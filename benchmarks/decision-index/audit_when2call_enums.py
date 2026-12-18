"""Post-score contract audit. Never imported by a reasoning module.

Report counts only. An out-of-catalog scalar is a discrepancy to review;
it does not change the answer key, the denominator, or the scoring policy.
"""
from collections import Counter
import json
from pathlib import Path

from score_core_public import DATASETS, read_jsonl, sha256


def conflicts(tool, args):
    props = tool["parameters"]["properties"]
    scalar = (str, int, float)
    names = []
    for key, value in args.items():
        allowed = props.get(key, {}).get("enum")
        if (type(value) not in scalar or not isinstance(allowed, list) or not allowed
                or not all(type(x) in scalar for x in allowed)):
            continue
        if str(value).strip().casefold() not in {str(x).strip().casefold() for x in allowed}:
            names.append(key)
    return names


def audit():
    src, targets, count = DATASETS["when2call-filtered-3423"]
    pins = json.loads(Path(__file__).with_name("core-public-baseline.json").read_bytes())
    ref = pins["source_provenance"]["when2call_source"]
    if sha256(src) != ref["input_sha256"] or sha256(targets) != ref["target_sha256"]:
        raise ValueError("Unexpected cohort")
    fields = Counter()
    calls = mismatches = 0
    seen = set()
    for row, gold in zip(read_jsonl(src), read_jsonl(targets), strict=True):
        key = row["request_id"]
        if key in seen or key != gold["request_id"]:
            raise ValueError("Population mismatch")
        seen.add(key)
        if gold["target_category"] != "tool_call":
            continue
        calls += 1
        chosen = json.loads(row["candidates"][gold["target_index"]])
        tools = [json.loads(m["本文"]) for m in row["materials"]]
        matching = [tool for tool in tools if tool["name"] == chosen["name"]]
        if len(matching) != 1:
            raise ValueError("No unique declared tool")
        bad = conflicts(matching[0], chosen["arguments"])
        fields.update(bad)
        mismatches += bool(bad)
    if len(seen) != count:
        raise ValueError("Incomplete cohort")
    return {"rows": count, "reference_calls": calls,
            "calls_with_unlisted_scalars": mismatches, "by_field": dict(fields)}


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
