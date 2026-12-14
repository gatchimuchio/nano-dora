# SPDX-License-Identifier: Apache-2.0
"""Summarize two sealed HDS proposal runs without exporting individual choices."""
import argparse
import json
from pathlib import Path
from score_science6_live import DATASET_SHA, read_key, SIZE, verify
from science6_trace import sha, json_bytes


def compare(before, after):
    records = [json.loads(path.read_bytes()) for path in (before, after)]
    for revision, record in zip(("science-6r6","science-6r7"), records):
        verify(record['identity']['version'] == revision and record['dataset_sha256'] == DATASET_SHA
               and record['state'] == 'SEALED_MODULE_FINGERPRINTS'
               and record['completed'] == SIZE and [r[0] for r in record['rows']]==list(range(SIZE)),
               "Data, source or scope mismatch")
        for i,candidate,law,digest in record["rows"]:
            verify((candidate is None and law is None and digest is None) or
                   (candidate in tuple("ABCD") and law and len(digest)==64), "Incomplete proof")
    old,new=records
    for field in ('runner_sha256','invariant_runtime_sha256'):
        verify(old[field]==new[field],"Changed signature or runtime")
    keys=read_key()
    def totals(data):
        rows=data['rows']
        return dict(proposed=sum(row[1] is not None for row in rows),
                    correct_proposals=sum(row[1]==keys[row[0]][0] for row in rows),
                    module_sha256=sha(json_bytes(data["identity"]["source_sha256"])))
    delta=[(a,b) for a,b in zip(old['rows'],new['rows'],strict=True) if a!=b]
    return dict(state='CANDIDATE_COMPARISON_ONLY',dataset_sha256=DATASET_SHA,checked=SIZE,
                r6=totals(old),r7=totals(new),changed=len(delta),unchanged=SIZE-len(delta),
                previously_adopted_changed=sum(a[1] is not None for a,b in delta),
                new_adoptions=sum(a[1] is None and b[1] is not None for a,b in delta),
                r6_seal=sha(before.read_bytes()),r7_seal=sha(after.read_bytes()),
                script_sha256=sha(Path(__file__).read_bytes()),full_e2e_score=None,
                scope="Development checks with synthetic references. A non-proposal returns to the core. "
                      "The number of matching proposals is not the score for a full live run.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before",type=Path)
    parser.add_argument("after",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    report=compare(args.before,args.after)
    with args.output.open('x',encoding='utf-8') as f:
        json.dump(report,f,sort_keys=True,indent=2)
        f.write("\n")
