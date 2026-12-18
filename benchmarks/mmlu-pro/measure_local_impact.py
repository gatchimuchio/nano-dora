"""Local impact audit without the encrypted prior-run checkpoint.

Input is a JSONL of question/options in source order, never the parquet.
Process the complete input, execute both HDS paths on every firing and
make no assertion about absolute accuracy on untouched rows.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

from mmlu_pro_hds import MMLUProCore, 回答成果名
from mmlu_pro_proof import VERSION, find_proof, verify_proof, proof_digest
from nanodora import 判断, 公開HDSコンパイラ


def compare(job):
    question, choices, proof = job
    off = 判断({"問い": question, "候補": choices, "資料": []})
    answer = off["採用"]
    before = ord(answer["ラベル"]) - 65 if answer else None
    hds = MMLUProCore(HDSコンパイラ=公開HDSコンパイラ(), 最大作用回数=40)
    result = hds.module_only(question, choices)
    accepted = result is not None and result.終端.value == "COMMIT"
    after = before
    if accepted:
        after = ord(result.状態.成果辞書()[回答成果名]) - 65
        if after != proof.index:
            raise ValueError("HDS and evidence disagree")
    return {"rule": proof.rule, "proof_sha256": proof_digest(proof),
            "adopted": accepted, "off": before, "on": after, "off_state": off["状態"]}


def records(path):
    with path.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if set(row) != {"question", "options"}:
                raise ValueError("Only question and options are allowed")
            q, c = row["question"], row["options"]
            if (not isinstance(q, str) or not q.strip() or not isinstance(c, list)
                    or not 2 <= len(c) <= 26 or not all(isinstance(t, str) and t.strip() for t in c)):
                raise ValueError("Invalid input")
            digest = sha256(json.dumps([q, c], ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
            yield digest, q, c


def run(path, dest, workers):
    if dest.exists():
        raise FileExistsError(dest)
    rows, jobs, positions = [], [], []
    for digest, q, c in records(path):
        proposal = find_proof(q, c)
        if proposal is not None:
            if not verify_proof(q, c, proposal):
                raise ValueError("Failed proposal verification")
            jobs.append((q, c, proposal))
            positions.append(len(rows))
        rows.append({"digest": digest, "pair": None})
    if not rows:
        raise ValueError("No input")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, result in zip(positions, pool.map(compare, jobs), strict=True):
            rows[i]["pair"] = result
    with dest.open("x", encoding="utf-8") as stream:
        json.dump({"version": VERSION, "rows": rows}, stream, sort_keys=True)
    print(json.dumps({"rows": len(rows), "proposed": len(jobs), "output_sha256": sha256(dest.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    run(args.input, args.out, args.workers)
