# SPDX-License-Identifier: Apache-2.0
"""Inspect pre-verification candidate presence without releasing answers or private rows."""
from collections import Counter
from pathlib import Path
from minidora.HDS構文化器_v1 import 公開HDSコンパイラ
from nanodora.scientific import ScientificCore, VERSION, _BLOCKED
from science6_trace import public_cases,input_sha,sha,must,json_bytes,source_tree,DATASET_SHA
from seal_science6_delta_signatures import signature
import json
import nanodora


def diagnose(direct,previous_seal):
    raw=Path(direct).read_bytes()
    data=json.loads(raw)
    preflight=json.loads(Path(previous_seal).read_bytes())
    must(data["state"]=="SEALED_UNSCORED" and not data['errors'] and
         preflight['dataset_sha256']==DATASET_SHA and preflight['completed']==198 and
         sha(json_bytes(preflight['identity']['source_sha256']))==sha(json_bytes(data["identity"]["source_sha256"])),
         "Baseline identity mismatch")
    must(data['size']==len(data['rows']),"Incomplete benchmark")
    # Select all prior fallbacks, including the one whose core choice was correct.
    selected={token for token,row in data['rows'].items() if not row["module_fired"]}
    totals=Counter(checked=0,missing_references=0,blocked_or_unbound=0,proposed=0,without_proposal=0,accepted=0)
    others=Counter(checked=0,proposed=0,accepted=0)
    seals={i:l for i,_,l,_ in preflight['rows']}
    for i,q,c in public_cases():
        token=input_sha(q,c)
        if seals[i] is not None:
            continue
        compiler=公開HDSコンパイラ()
        kernel=compiler.問題コンパイル束(q,c)
        core=ScientificCore(HDSコンパイラ=compiler,最大作用回数=40)
        coords=sorted((x for x in kernel.意味IR.座標 if str(x.座標ID).startswith("選択肢:")),key=lambda x:x.座標ID)
        bound=tuple(str(x.内容) for x in coords)==c and all(x.値状態 not in _BLOCKED for x in coords)
        proposal=core.module_action(kernel,q,c)
        accepted=signature(i,q,c)[2] is not None
        counts=totals if token in selected else others
        counts["checked"]+=1
        counts["proposed"]+=proposal is not None
        counts["accepted"]+=accepted
        if token in selected:
            totals['blocked_or_unbound']+=not bound
            totals['without_proposal']+=proposal is None
            totals['missing_references']+=not data['rows'][token]['final_refs']
    must(totals['checked']==len(selected),"Cohort differs")
    return dict(version=VERSION,source_sha256=sha(json_bytes(source_tree(nanodora))),
                baseline_ledger_sha256=sha(raw),baseline_pending_reader_cases=totals,
                other_cases_without_r6_reader=others,script_sha256=sha(Path(__file__).read_bytes()),
                state="CANDIDATE_DIAGNOSTIC_ONLY",dataset_sha256=DATASET_SHA,
                scope="Ignores correctness and answer labels. Recomputes module_action and compares acceptance with synthetic references. Not an E2E score.")
if __name__=='__main__':
    import sys
    result=diagnose(sys.argv[1],sys.argv[2])
    print(json.dumps(result,sort_keys=True,indent=2))
