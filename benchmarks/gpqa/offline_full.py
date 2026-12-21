#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Fresh CPU-only, reference-free GPQA execution with separated scoring.

Only the prepare/score process reads the original dataset. The predict process
accepts shuffled questions and candidates (no gold or explanation), and writes
only private bound verdicts. Publish score aggregates, never inputs/rows.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
import json
import multiprocessing
import os
from pathlib import Path
import random
import sys
import time

DATASET_SHA="41d1213cd7a4998605a26c2798500652572007161b3a92817ba46b35befcd305"
SIZE=198
LABELS="ABCD"


def digest(b):
    return hashlib.sha256(b).hexdigest()


def canonical(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")


def save(path, data):
    with path.open("xb") as f:
        f.write(canonical(data)+b"\n")


def prepare(dataset,inputs,key):
    assert digest(dataset.read_bytes())==DATASET_SHA, "Original dataset mismatch"
    rng=random.Random(0)
    blind,answers=[],[]
    with dataset.open(encoding="utf-8-sig",newline="") as f:
        for i,row in enumerate(csv.DictReader(f)):
            correct=row["Correct Answer"]
            options=[row[f"Incorrect Answer {n}"] for n in (1,2,3)]+[correct]
            rng.shuffle(options)
            q=row["Question"]
            signature=digest(canonical([q,options]))
            blind.append({"index":i,"question":q,"choices":options,"input_sha256":signature})
            answers.append({"index":i,"answer":LABELS[options.index(correct)],"domain":row["High-level domain"],"input_sha256":signature})
    assert len(blind)==len(answers)==SIZE
    save(inputs,blind)
    save(key,answers)


def sources():
    import nanodora,minidora
    roots={"nanodora":Path(nanodora.__file__).resolve().parent,
           "minidora":Path(minidora.__file__).resolve().parent}
    return {f"{pkg}/{f.relative_to(root)}":digest(f.read_bytes())
            for pkg,root in roots.items() for f in sorted(root.rglob("*.py"))}


def one(row):
    from nanodora import 判断
    assert set(row)=={"index","question","choices","input_sha256"}
    assert digest(canonical([row["question"],row["choices"]]))==row["input_sha256"]
    assert isinstance(row["choices"],list) and len(row["choices"])==4
    result=判断({"問い":row["question"],"候補":row["choices"]},科学モジュール=True)
    assert not any(m=="nanodora.scientific" or m=="nanodora.legacy_contract"
                   or m.startswith("nanodora._legacy80") or m.startswith("minidora.科学専門能力")
                   for m in sys.modules), "Historical evaluator loaded in the general inference worker"
    state=result["状態"]
    choice=(result["採用"] or {}).get("ラベル")
    assert state in ("COMMIT","SUSPEND")
    assert (choice in tuple(LABELS)) if state=="COMMIT" else choice is None
    return {"index":row["index"],"input_sha256":row["input_sha256"],
            "state":state,"choice":choice,
            "law":(result.get("科学計算根拠") or {}).get("law")}


def predict(inputs,output,workers):
    from nanodora.general_science import VERSION
    assert os.environ.get("PYTHONHASHSEED")=="0"
    assert 1<=workers<=16
    before=sources()
    raw=inputs.read_bytes()
    rows=json.loads(raw)
    assert [r["index"] for r in rows]==list(range(SIZE))
    started=time.monotonic()
    with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context("spawn")) as pool:
        predictions=list(pool.map(one,rows))
    assert before==sources(),"Source drift during execution"
    save(output,{"state":"SEALED_UNSCORED","requested":SIZE,"completed":len(predictions),
                 "source_tree_sha256":digest(canonical(before)),"script_sha256":digest(Path(__file__).read_bytes()),
                 "input_sha256":digest(raw),"module_version":VERSION,"workers":workers,
                 "wall_seconds":round(time.monotonic()-started,3),"rows":predictions})


def score(inputs,key,predictions,output):
    inraw=inputs.read_bytes()
    ledgerraw=predictions.read_bytes()
    ledger=json.loads(ledgerraw)
    answers=json.loads(key.read_bytes())
    rows=ledger["rows"]
    assert ledger["state"]=="SEALED_UNSCORED" and ledger["requested"]==ledger["completed"]==SIZE
    assert ledger["script_sha256"]==digest(Path(__file__).read_bytes())
    assert digest(inraw)==ledger["input_sha256"]
    assert [r["index"] for r in rows]==[r["index"] for r in answers]==list(range(SIZE))
    assert len(answers)==SIZE
    total=Counter(correct=0,incorrect=0,suspended=0)
    domains={}
    laws=Counter()
    for row,answer in zip(rows,answers,strict=True):
        assert row["input_sha256"]==answer["input_sha256"]
        state,choice=row["state"],row["choice"]
        assert state in ("COMMIT","SUSPEND") and (choice in tuple(LABELS) if state=="COMMIT" else choice is None)
        outcome="suspended" if state=="SUSPEND" else ("correct" if choice==answer["answer"] else "incorrect")
        total[outcome]+=1
        domains.setdefault(answer["domain"],Counter(correct=0,incorrect=0,suspended=0))[outcome]+=1
        if row["law"]:
            laws[row["law"]]+=1
    assert sum(total.values())==SIZE
    report={
        "benchmark":"GPQA Diamond","scope":"fresh reference-free CPU-only general scientific-module route",
        "science_profile":"general","legacy_dispatch_enabled":False,"historical_cohort_exposed":True,
        "state":"COMPLETED","requested":SIZE,"completed":SIZE,
        **dict(total),"accuracy_percent":100*total["correct"]/SIZE,
        "target_198_correct_reached":total["correct"]==SIZE,
        "dataset_sha256":DATASET_SHA,"module_version":ledger["module_version"],
        "source_tree_sha256":ledger["source_tree_sha256"],"script_sha256":ledger["script_sha256"],
        "input_sha256":ledger["input_sha256"],"ledger_sha256":digest(ledgerraw),
        "workers":ledger["workers"],"wall_seconds":ledger["wall_seconds"],
        "by_domain":{k:dict(v) for k,v in domains.items()},"adopted_module_laws":dict(laws),
        "external_search":False,"external_ai":False,"prior_run_reuse":False,
        "source_commit":os.environ.get("GITHUB_SHA"),"run_id":os.environ.get("GITHUB_RUN_ID"),
    }
    save(output,report)
    print(json.dumps({k:report[k] for k in ("state","completed","correct","incorrect","suspended","accuracy_percent","target_198_correct_reached")},sort_keys=True))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    for name,args in (("prepare",("dataset","inputs","key")),("predict",("inputs","output")),("score",("inputs","key","predictions","output"))):
        s=sub.add_parser(name)
        for arg in args:
            s.add_argument(arg,type=Path)
        if name=="predict":
            s.add_argument("--workers",type=int,default=4)
    a=p.parse_args()
    if a.action=="prepare":
        prepare(a.dataset,a.inputs,a.key)
    elif a.action=="predict":
        predict(a.inputs,a.output,a.workers)
    else:
        score(a.inputs,a.key,a.predictions,a.output)

if __name__=="__main__":
    main()
