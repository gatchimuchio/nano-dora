# SPDX-License-Identifier: Apache-2.0
"""Independently audit and score the revised ON comparison across chained replays."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from score_science6_live import SIZE, read_key, score, verify
from score_science6_delta import audit_score as audit_original_delta


def digest(value):
    return hashlib.sha256(value).hexdigest()


_CASE_LINEAGE = {"on_replayed_in_revision", "unchanged_verdict_reused_from"}


def strip_case_lineage(row):
    return {k: v for k, v in row.items() if k not in _CASE_LINEAGE}


def audit_score(prior_raw, updated_raw, manifest_raw, seals_raw, original_raw, original_seal_raw):
    # Independently verify the predecessor against the original, all-row LIVE replay.
    # This prevents a chained revision from trusting unaudited carried-forward rows.
    verified_predecessor = audit_original_delta(
        original_raw, prior_raw, manifest_raw, (original_seal_raw, seals_raw[0])
    )
    prior_result = score(prior_raw, manifest_raw)
    result = score(updated_raw, manifest_raw)
    old, new = map(json.loads, (prior_raw, updated_raw))
    old_seal, new_seal = map(json.loads, seals_raw)
    expected_revision_comparison = (
        new["original_full_verdict_sha256"] == digest(prior_raw)
        and new["module_verdict_seals_sha256"] == [digest(s) for s in seals_raw]
        and old_seal["identity"] == old["identity"] and new_seal["identity"] == new["identity"]
        and old_seal["invariant_runtime_sha256"] == new_seal["invariant_runtime_sha256"]
        and old_seal["completed"] == new_seal["completed"] == SIZE
        and old["acquisition_manifest_sha256"] == new["acquisition_manifest_sha256"] == digest(manifest_raw)
        and old["fresh_live_pairs"] == new["fresh_live_pairs"] == SIZE
        and not old["reused_prior_runs"] and not new["reused_prior_runs"]
        and new["scope"]["same_run_delta"] and new["scope"]["new_external_acquisitions"] == 0
    )
    verify(expected_revision_comparison,"Original cohort, proof fingerprints or revised observations differ")
    verify(verified_predecessor["verdict_sha256"] == prior_result["verdict_sha256"]
           and verified_predecessor["correct"] == prior_result["correct"],
           "Predecessor verification differs")
    total = Counter()
    domains = {}
    key = read_key()
    for i,(before, after, a, b, (label,domain)) in enumerate(zip(
        old["rows"],new["rows"],old_seal["rows"],new_seal["rows"],key,strict=True
    )):
        verify(before["index"]==after["index"]==a[0]==b[0]==i,"Wrong case alignment")
        changed=a!=b
        verify(after["on_replayed_in_revision"]==changed,"Case lineage does not match proof comparison")
        unaffected=("observation_sha256","off_choice","off_status","final_references_sha256")
        verify(all(before[k]==after[k] for k in unaffected),"Revised ON altered OFF input or outcome")
        for verdict, signature in ((before,a),(after,b)):
            verify(
                ((verdict["choice"],verdict["module_law"])==tuple(signature[1:3]) and signature[3]) if verdict["module_fired"]
                else signature[1:]==[None,None,None],
                "Wrong final verdict or scientific law associated with proof signature",
            )
        if not changed:
            verify(
                strip_case_lineage(after) == {**strip_case_lineage(before),"module_version":new["identity"]["version"]}
                and after["unchanged_verdict_reused_from"]==old["identity"]["version"],
                "Unchanged outcome was not copied with original provenance",
            )
        prior_yes,current_yes=before["choice"]==label,after["choice"]==label
        for counts in (total,domains.setdefault(domain,Counter())):
            counts["previous_live_correct"]+=prior_yes
            counts["revision_live_correct"]+=current_yes
            counts["revision_gain"]+=current_yes and not prior_yes
            counts["revision_regression"]+=prior_yes and not current_yes
            counts["on_replayed_in_revision"]+=changed
    verify(
        total["previous_live_correct"]==prior_result["correct"] and total["revision_live_correct"]==result["correct"]
        and prior_result["off_correct"]==result["off_correct"]
        and total["on_replayed_in_revision"]==result["paired_on_replayed_with_same_fresh_inputs"]
        and SIZE-total["on_replayed_in_revision"]==result["unchanged_ons_carried_forward_same_live_run"]
        and prior_result["correct"]+total["revision_gain"]-total["revision_regression"]==result["correct"],
        "Independent revision tally does not match combined ledger",
    )
    return {
        **result, "versus_previous_same_cohort":total, "version_comparison_by_domain":domains,
        "cohort_chain":{
            "initial_full_verdict_sha256":digest(original_raw),
            "previous_verdict_sha256":digest(prior_raw),
            "current_verdict_sha256":digest(updated_raw),
            "previous_revision_checked":True,
        },
        "delta_scorer_sha256":digest(Path(__file__).read_bytes()),
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for field in ("prior","updated","manifest","old_seal","new_seal","original","original_seal","summary"):
        p.add_argument(field,type=Path)
    args=p.parse_args()
    verify(not args.summary.exists(),"Refusing to overwrite score report")
    result=audit_score(args.prior.read_bytes(),args.updated.read_bytes(),args.manifest.read_bytes(),
                       (args.old_seal.read_bytes(),args.new_seal.read_bytes()),
                       args.original.read_bytes(),args.original_seal.read_bytes())
    temp=args.summary.with_suffix(".partial")
    temp.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    temp.replace(args.summary)
    print(json.dumps({k:result[k] for k in ("state","completed","off_correct","correct","accuracy_percent_all",
                  "failures","paired_on_replayed_with_same_fresh_inputs","unchanged_ons_carried_forward_same_live_run",
                  "versus_previous_same_cohort","module_fired","module_fired_correct")},ensure_ascii=False))


if __name__=="__main__":
    main()
