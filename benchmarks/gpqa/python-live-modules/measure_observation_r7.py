# SPDX-License-Identifier: Apache-2.0
"""Measure the complete set of inputs recognized by the observation reader."""
import argparse
from itertools import permutations
import json
from pathlib import Path
import time
import uuid

import nanodora
from nanodora.observation_scope import find_observation_scope
from nanodora.scientific import VERSION
from run_modules_live import infer
from run_science6r6_direct_live import validate_row, now
from science6_trace import (
    DATASET_SHA, atomic_write, frozen_identity, input_sha, json_bytes,
    must, public_cases, sha, source_tree,
)


def identity():
    return dict(module_version=VERSION, module_sha256=sha(json_bytes(source_tree(nanodora))),
                frozen=frozen_identity(), script_sha256=sha(Path(__file__).read_bytes()),
                dataset=DATASET_SHA)


def eligible():
    return [(i,q,c) for i,q,c in public_cases() if find_observation_scope(q,c)]


def measure(path):
    must(not path.exists(), "Use an unused ledger path")
    pin=identity()
    must(VERSION=="science-6r7","Expected R7")
    start=time.monotonic()
    cases=eligible()
    must(len(cases)>0, "No eligible questions")
    data=dict(run_id=uuid.uuid4().hex, identity=pin, started=now(), rows=[], state="RUNNING")
    atomic_write(path,json_bytes(data))
    for _,q,c in cases:
        expected,=find_observation_scope(q,c)
        permutations_checked=0
        for order in permutations(c):
            p,=find_observation_scope(q,order)
            must((order[p[0]],p[1:])==(c[expected[0]],expected[1:]),"Order sensitivity")
            permutations_checked+=1
        row=infer(q,c)
        validate_row(row)
        data["rows"].append(dict(row,input_sha256=input_sha(q,c),permutations=permutations_checked))
    must(identity()==pin,"Source changed")
    data.update(state="SEALED_UNSCORED",ended=now(),seconds=round(time.monotonic()-start,3))
    atomic_write(path,json_bytes(data))
    print(data["state"],len(cases))


def score(path,out):
    from score_science6_live import read_key
    raw=path.read_bytes()
    ledger=json.loads(raw)
    must(ledger['state']=='SEALED_UNSCORED' and ledger['identity']==identity(),"Invalid ledger")
    keys=read_key()
    n=off=on=used=refs=perm=suspended=0
    for (i,q,c),row in zip(eligible(),ledger['rows'],strict=True):
        validate_row(row)
        must(row["input_sha256"]==input_sha(q,c),"Input mismatch")
        n+=1
        off+=row['off_choice']==keys[i][0]
        on+=row['choice']==keys[i][0]
        used+=row['module_law']=="first_visible_single_channel_distribution"
        refs+=row['final_refs']>0
        perm+=row['permutations']
        suspended+=row['status']=='SUSPEND'
    report=dict(state="COMPLETED_TARGETED_DIRECT_E2E",identity=ledger['identity'],
                started=ledger['started'],ended=ledger["ended"],wall_seconds=ledger["seconds"],
                run_id=ledger['run_id'],ledger_sha256=sha(raw),measured=n,core_correct=off,
                module_enabled_correct=on,reader_adopted=used,with_references=refs,
                permutations_checked=perm,suspended=suspended,full_score=None,
                scope="All inputs with a proposal from the new conditional observation reader. "
                      "New paired LIVE references. Development set only. Not the residual four or a full rerun.")
    with out.open("x",encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2,sort_keys=True)
        f.write("\n")
    print(n,off,on,used,refs)


if __name__=="__main__":
    import os
    must(os.environ.get("PYTHONHASHSEED")=="0","Set PYTHONHASHSEED=0")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger",type=Path)
    parser.add_argument("--report",type=Path)
    args=parser.parse_args()
    if args.report:
        score(args.ledger,args.report)
    else:
        measure(args.ledger)
