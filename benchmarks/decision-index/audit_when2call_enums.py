"""Post-score contract audit. Never imported by a reasoning module.

Report counts only. An out-of-catalog scalar is a discrepancy to review;
it does not change the answer key, the denominator, or the scoring policy.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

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


def argument_keys(tool, args):
    """Count exact top-level names. A missing name need not mean a failed call."""
    schema = tool["parameters"]
    required = schema.get("required", [])
    declared = schema["properties"]
    if (not isinstance(required, list) or not all(isinstance(k, str) for k in required)
            or not isinstance(declared, dict) or not isinstance(args, dict)):
        raise ValueError("Invalid call or schema")
    missing = set(required) - args.keys()
    undeclared = args.keys() - declared.keys()
    case_only = {k for k in missing if any(k.casefold() == v.casefold() for v in undeclared)}
    return missing, undeclared, case_only


def exact_input(row):
    """Compare all supplied text, preserving multiplicity but ignoring order."""
    return (row["question"], tuple(sorted(m["本文"] for m in row["materials"])),
            tuple(sorted(row["candidates"])))


def request_signature(row):
    """Compare a shared request and call, not the other three alternatives."""
    offered = [s for s in row["candidates"] if s.lstrip().startswith("{")]
    if len(offered) != 1:
        return None
    call = json.loads(offered[0])
    if not isinstance(call, dict) or set(call) != {"name", "arguments"}:
        return None
    question = " ".join(re.sub(r"[,?]", " ", row["question"].casefold()).split())
    return (question, tuple(sorted(m["本文"] for m in row["materials"])),
            json.dumps(call, sort_keys=True))


def audit():
    src, targets, count = DATASETS["when2call-filtered-3423"]
    pins = json.loads(Path(__file__).with_name("core-public-baseline.json").read_bytes())
    ref = pins["source_provenance"]["when2call_source"]
    if sha256(src) != ref["input_sha256"] or sha256(targets) != ref["target_sha256"]:
        raise ValueError("Unexpected cohort")
    fields = Counter()
    categories = defaultdict(Counter)
    complete_inputs = defaultdict(set)
    key_checks = Counter(dict(missing_required=0, undeclared=0,
                              missing_with_case_variant=0, any_name_difference=0))
    calls = mismatches = 0
    seen = set()
    for row, gold in zip(read_jsonl(src), read_jsonl(targets), strict=True):
        key = row["request_id"]
        if key in seen or key != gold["request_id"]:
            raise ValueError("Population mismatch")
        seen.add(key)
        complete_inputs[exact_input(row)].add(row["candidates"][gold["target_index"]])
        signature = request_signature(row)
        if signature is not None:
            categories[signature][gold["target_category"]] += 1
        if gold["target_category"] != "tool_call":
            continue
        calls += 1
        chosen = json.loads(row["candidates"][gold["target_index"]])
        tools = [json.loads(m["本文"]) for m in row["materials"]]
        matching = [tool for tool in tools if tool["name"] == chosen["name"]]
        if len(matching) != 1:
            raise ValueError("No unique declared tool")
        bad = conflicts(matching[0], chosen["arguments"])
        missing, extra, case_only = argument_keys(matching[0], chosen["arguments"])
        key_checks.update(missing_required=int(bool(missing)), undeclared=int(bool(extra)),
                          missing_with_case_variant=int(bool(case_only)),
                          any_name_difference=int(bool(missing or extra)))
        fields.update(bad)
        mismatches += bool(bad)
    if len(seen) != count:
        raise ValueError("Incomplete cohort")
    groups = list(categories.values())
    return {"rows": count, "reference_calls": calls,
            "reference_call_argument_names": dict(key_checks),
            "exact_inputs_ignoring_order": {
                "distinct_groups": len(complete_inputs),
                "different_reference_texts": sum(len(answers) > 1 for answers in complete_inputs.values())
            },
            "normalized_request_and_call": {
                "other_alternatives_compared": False,
                "eligible_rows": sum(c.total() for c in groups),
                "repeated_groups": sum(c.total() > 1 for c in groups),
                "different_reference_categories": sum(len(c) > 1 for c in groups),
            },
            "calls_with_unlisted_scalars": mismatches, "by_field": dict(fields)}


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
