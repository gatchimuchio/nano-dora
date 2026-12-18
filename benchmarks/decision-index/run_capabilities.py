"""Paired diagnosis. The default evaluates OFF and ON only where they can differ.

Use --all-rows for a full run. The only input is the question-only JSONL
produced by prepare_public.py / prepare_hle_core_inputs.py or an equivalent
local fixture. No targets, network, tool execution or GPQA solvers.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

from modules.capability import SCOPES, admit_wide, judge, propose


def sha(path):
    h = sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def source_hash(scope):
    root = Path(__file__).resolve().parent
    files = [Path(__file__), root / "modules/capability.py", root / "modules/evidence.py"]
    if scope == "combined":
        files.append(root / "modules/combined.py")
        for name in sorted(SCOPES):
            files.extend(sorted((root / "modules" / name).glob("*.py")))
    else:
        files.extend(sorted((root / "modules" / scope).glob("*.py")))
    return {str(x.resolve().relative_to(root).as_posix()): sha(x) for x in files}


def result(reply):
    return {
        "state": reply["状態"],
        "selected_index": ord(reply["採用"]["ラベル"]) - 65 if reply["採用"] else None,
        "reasons": reply["理由"], "residuals": reply["残差"],
        "retained": reply.get("未解のまま保持した入力残差", []),
        "probability_returned": False, "selected_probability": None,
    }


def evaluate(job):
    dataset, row, full, *flags = job
    if not row["request_id"].startswith(SCOPES[dataset]):
        raise ValueError("Input file does not match its declared cohort")
    scope = "combined" if flags and flags[0] else dataset
    output = {"request_id": row["request_id"], "rule": None, "adopted": False,
              "off": None, "on": None, "digest": None}
    p = propose(scope, row)
    if not 2 <= len(row["candidates"]) <= 26:
        if dataset != "evalsafe" or len(row["candidates"]) <= 26:
            raise ValueError("Unsupported candidate count")
        # Preserve the public API's recorded error. Never silently trim a list.
        bad = {"state": "ERROR", "selected_index": None, "error_type": "入力不正",
               "reasons": [], "residuals": [], "retained": [],
               "probability_returned": False, "selected_probability": None}
        if p is None:
            return dict(output, off=bad, on=bad)
        answer = admit_wide(row, p)
        from dataclasses import asdict
        output.update(rule=p.evidence.rule, digest=p.digest,
                      evidence_sha256=sha256(json.dumps(asdict(p), sort_keys=True).encode()).hexdigest())
        return dict(output, off=bad, on=answer if answer is not None else bad, adopted=answer is not None)
    if p is None and not full:
        return output
    pair = judge(scope, row)
    if p is not None:
        output.update(rule=p.evidence.rule, digest=p.digest,
                      evidence_sha256=sha256(json.dumps(pair["proposal"], sort_keys=True).encode()).hexdigest())
    return dict(output, adopted=pair["adopted"], off=result(pair["off"]), on=result(pair["on"]))


def run(scope, path, dest, workers=1, full=False, combined=False):
    if workers < 1:
        raise ValueError("Expected positive worker count")
    configuration = "combined" if combined else scope
    sources = source_hash(configuration)
    initial = sha(path)
    ids = set()
    metadata = dest.with_suffix(".manifest.json")
    if dest.exists() or metadata.exists() or metadata == dest:
        raise FileExistsError("Choose a new output path")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with path.open(encoding="utf-8") as f, dest.open("x", encoding="utf-8", newline="\n") as out:
        jobs = ((scope, json.loads(line), full, combined) for line in f)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for r in pool.map(evaluate, jobs, chunksize=2):
                if r["request_id"] in ids:
                    raise ValueError("Duplicate input identifier")
                ids.add(r["request_id"])
                out.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
    if not ids or sources != source_hash(configuration) or initial != sha(path):
        raise ValueError("Empty or changed input / module")
    meta = {"schema": "decision-capability-v1", "scope": scope, "rows": len(ids),
            "mode": "all" if full else "impact", "workers": workers,
            "configuration": configuration,
            "input_sha256": initial, "source_sha256": sources, "output_sha256": sha(dest)}
    with metadata.open("x", encoding="utf-8") as f:
        json.dump(meta, f, sort_keys=True, indent=2)
    return meta


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--scope", required=True, choices=tuple(SCOPES))
    cli.add_argument("--input", required=True, type=Path)
    cli.add_argument("--out", required=True, type=Path)
    cli.add_argument("--workers", type=int, default=1)
    cli.add_argument("--all-rows", action="store_true")
    cli.add_argument("--combined", action="store_true",
                     help="Apply all six modules. Scope identifies only the input and scoring contract.")
    args = cli.parse_args()
    print(json.dumps(run(args.scope, args.input, args.out, args.workers, args.all_rows, args.combined)))
