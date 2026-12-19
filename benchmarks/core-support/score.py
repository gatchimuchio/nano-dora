"""Score completed and sealed shards separately from inference."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def rows(path):
    return [json.loads(line) for line in path.open(encoding="utf-8") if line.strip()]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--predictions", type=Path, nargs="+", required=True)
    p.add_argument("--targets", type=Path, required=True)
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    source = rows(a.input)
    input_sha = hashlib.sha256(a.input.read_bytes()).hexdigest()
    targets = rows(a.targets)
    ids = {r.get("request_id", r.get("question_id", i)): i for i, r in enumerate(source)}
    if len(ids) != len(source) or len(targets) != len(source):
        raise ValueError("Input and target cohort mismatch")
    keyed = {r.get("request_id", r.get("question_id", i)): r.get("target_index", r.get("answer_index"))
             for i, r in enumerate(targets)}
    if set(keyed) != set(ids) or any(type(k) is not int or k < 0 for k in keyed.values()):
        raise ValueError("Invalid target cohort")
    seen = set()
    totals = Counter()
    modes = set()
    for path in a.predictions:
        md = json.loads(path.with_suffix(path.suffix + ".manifest.json").read_text())
        predictions = rows(path)
        if (md["input_sha256"] != input_sha or md["target"] != len(source)
                or md["completed"] != len(predictions)
                or md["predictions_sha256"] != hashlib.sha256(path.read_bytes()).hexdigest()):
            raise ValueError("Prediction manifest mismatch")
        modes.add((md["mode"], md["corpus_sha256"], md["budget"], md["recovery"], md["shards"]))
        for r in predictions:
            identifier = r["id"]
            if identifier not in ids or identifier in seen or ids[identifier] != r["position"]:
                raise ValueError("Invalid/duplicate prediction")
            if r["position"] % md["shards"] != md["shard"]:
                raise ValueError("Invalid prediction shard")
            seen.add(identifier)
            status, choice = r["status"], r["choice"]
            if status == "COMMIT":
                candidates = source[ids[identifier]].get("options", source[ids[identifier]].get("candidates"))
                if not isinstance(choice, str) or len(choice) != 1 or not 0 <= ord(choice)-65 < len(candidates):
                    raise ValueError("Invalid committed label")
                totals["correct" if ord(choice)-65 == keyed[identifier] else "wrong"] += 1
            elif choice is None and status in {"SUSPEND", "FAIL", "ERROR"}:
                totals[status.lower()] += 1
            else:
                raise ValueError("Invalid terminal")
    if len(modes) != 1:
        raise ValueError("Cannot combine incompatible modes or configurations")
    report = {"target": len(source), "completed": len(seen), "unmeasured": len(source)-len(seen),
              **{k: totals[k] for k in ("correct", "wrong", "suspend", "fail", "error")},
              "perfect": totals["correct"] == len(source)}
    a.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
