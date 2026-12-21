# SPDX-License-Identifier: Apache-2.0
"""Compare R7 and R8 locally on only the four misses of the sealed R6 subset.

Prepare once, run once per version in separate processes, then score under R8.
Only prepare and score open the previous ledger or derive the answer key.
"""
import argparse
from itertools import permutations
import json
import os
from pathlib import Path

import nanodora
from nanodora.scientific import VERSION
from science6_trace import (
    DATASET_SHA, LABELS, TERMINALS, atomic_write, frozen_identity, input_sha,
    json_bytes, must, public_cases, sha, source_tree,
)

# Published in 2026-12-14-science6r6-18-DIRECT-E2E.json and science6r7-CANDIDATES.json.
R6_LEDGER = "190943f480fc9c8708fb8924c9b36b33d02b1345b3ff0ebff79f101a9c9bcb66"
R7_SOURCE = "7cb11f6e0cc055ce55f52cc537ce17662f5766eaaceb41d5c226fd9af675f03a"
VERSIONS = ("science-6r7", "science-6r8")


def residual_key(path):
    from score_science6_live import read_key

    raw = path.read_bytes()
    must(sha(raw) == R6_LEDGER, "Expected the original R6 targeted ledger")
    ledger = json.loads(raw)
    must(ledger["identity"]["frozen"] == frozen_identity(), "Core or input helpers changed")
    keys = read_key()
    selected = {}
    for i, q, choices in public_cases():
        digest = input_sha(q, choices)
        row = ledger["rows"].get(digest)
        if row is not None and row["choice"] != keys[i][0]:
            selected[digest] = keys[i][0]
    must(len(selected) == 4, "Wrong R6 residual cohort")
    return selected


def judge(question, choices):
    return nanodora.判断({"問い": question, "候補": list(choices)}, 科学モジュール=True, 科学プロファイル="development")


def normalized_proof(proof):
    return {k: v for k, v in proof.items() if k not in ("index", "candidates_sha256")}


def permutations_checked(question, choices, answer, proof):
    if proof is None:
        return 0
    must(answer and answer["ラベル"] == LABELS[proof["index"]], "Unbound proof")
    count = 0
    for order in permutations(choices):
        result = judge(question, order)
        adopted = result["科学計算根拠"]
        must(result["状態"] == "COMMIT" and adopted and normalized_proof(adopted) == normalized_proof(proof)
             and result["採用"]["ラベル"] == LABELS[adopted["index"]]
             and order[adopted["index"]] == result["採用"]["本文"] == answer["本文"],
             "Order-dependent answer or proof")
        count += 1
    return count


def source_digest():
    return sha(json_bytes(source_tree(nanodora)))


def run(folder):
    must(VERSION in VERSIONS, "Expected R7 or R8")
    output = folder / f"{VERSION}.private.json"
    must(not output.exists(), "Version already measured")
    source = source_digest()
    manifest = (folder / "cohort.private.json").read_bytes()
    selected = set(json.loads(manifest))
    must(len(selected) == 4, "Only the four residual cases may be measured")
    rows = {}
    for _, q, choices in public_cases():
        digest = input_sha(q, choices)
        if digest not in selected:
            continue
        response = judge(q, choices)
        answer, proof = response["採用"], response["科学計算根拠"]
        rows[digest] = dict(status=response["状態"], choice=answer and answer["ラベル"],
                            adopted=proof is not None,
                            permutations=permutations_checked(q, choices, answer, proof))
    must(set(rows) == selected and source == source_digest(), "Incomplete or changed run")
    seal = dict(version=VERSION, module_sha256=source, frozen=frozen_identity(),
                manifest_sha256=sha(manifest), script_sha256=sha(Path(__file__).read_bytes()),
                state="SEALED_UNSCORED", rows=rows)
    atomic_write(output, json_bytes(seal))
    print(VERSION, seal["state"], len(rows))


def score(folder, baseline, report):
    must(VERSION == VERSIONS[1], "Score under R8")
    keys = residual_key(baseline)
    manifest = sha(json_bytes(sorted(keys)))
    script = sha(Path(__file__).read_bytes())
    results = {}
    for version, source in zip(VERSIONS, (R7_SOURCE, source_digest()), strict=True):
        raw = (folder / f"{version}.private.json").read_bytes()
        seal = json.loads(raw)
        rows = seal["rows"]
        must(seal["state"] == "SEALED_UNSCORED" and seal["version"] == version
             and seal["module_sha256"] == source and seal["frozen"] == frozen_identity()
             and seal["manifest_sha256"] == manifest and seal["script_sha256"] == script
             and set(rows) == set(keys), "Source, cohort or execution mismatch")
        for row in rows.values():
            commit = row["status"] == "COMMIT"
            must(row["status"] in TERMINALS and (row["choice"] in tuple(LABELS) if commit
                 else row["choice"] is None) and (commit or not row["adopted"])
                 and row["permutations"] == (24 if row["adopted"] else 0), "Invalid terminal")
        correct = sum(rows[d]["choice"] == key for d, key in keys.items())
        suspended = sum(r["status"] == "SUSPEND" for r in rows.values())
        results[version] = dict(correct=correct, suspended=suspended, ledger_sha256=sha(raw),
                                incorrect_answered=len(keys) - correct - suspended,
                                adopted=sum(r["adopted"] for r in rows.values()),
                                api_permutations=sum(r["permutations"] for r in rows.values()),
                                module_sha256=source)
    summary = dict(state="COMPLETED_TARGETED_LOCAL", benchmark="GPQA Diamond",
                   measured_denominator=len(keys), full_score=None, full_rerun=False,
                   scope="R6 residual items only. Public API with scientific modules, no references. "
                         "For each adoption all orders must commit the same text and normalized proof. "
                         "Development items only. No estimate of full-set performance.",
                   dataset_sha256=DATASET_SHA, baseline_sha256=R6_LEDGER, manifest_sha256=manifest,
                   script_sha256=script, frozen=frozen_identity(), results=results)
    with report.open("x", encoding="utf-8") as f:
        json.dump(summary, f, sort_keys=True, indent=2)
        f.write("\n")
    print(json.dumps(results, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare", metavar="R6_LEDGER", type=Path)
    mode.add_argument("--run", action="store_true")
    mode.add_argument("--score", metavar="R6_LEDGER", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    must(os.environ.get("PYTHONHASHSEED") == "0", "Set PYTHONHASHSEED=0")
    if args.prepare:
        cohort = sorted(residual_key(args.prepare))
        args.folder.mkdir(mode=0o700)
        atomic_write(args.folder / "cohort.private.json", json_bytes(cohort))
    elif args.run:
        run(args.folder)
    elif args.report:
        score(args.folder, args.score, args.report)
    else:
        parser.error("--score requires --report")
