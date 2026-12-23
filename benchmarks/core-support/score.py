"""Score completed and sealed shards separately from inference."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def rows(path):
    return [json.loads(line) for line in path.open(encoding="utf-8") if line.strip()]


# Fixed, non-content categories. Neither residual text, source IDs, proof
# spans, candidate indices nor any other row-level values are emitted.
_ROUTES=("tool","graph","semantic","definition","formula","logic","document","blank",
         "registered_document","registered_calculation","quantity_proof","affine_proof","statement","statement_parsed","frame","frame_parsed","unrecognized")
_SHAPES=("length_short","length_medium","length_long","multi_sentence","single_sentence",
         "question_what","question_which","question_how","question_why","question_when_where",
         "question_boolean","question_other","choices_numeric","choices_boolean","choices_structured",
         "choices_clauses","choices_short_phrases","choices_mixed","format_choice","format_score","format_yes_no","format_noul")
_FAMILIES={
    "参照関係寄与:宣言ツール適合":"tool",
    "参照関係寄与:事実結合":"graph",
    "参照関係寄与:意味関係記憶":"semantic",
    "参照関係寄与:複合命題証明":"statement",
    "参照関係寄与:明示意味役割":"frame",
    "参照関係寄与:定義関係記憶":"definition",
    "参照関係寄与:専門数量":"quantity",
    "参照関係寄与:登録能力整合":"registered",
    "参照関係寄与:外部明示関係":"external",
}
_RESIDUALS={
    "question_semantic_loss":("問題意味損失",),
    "candidate_semantic_loss":("候補意味損失",),
    "conflict_or_ambiguity":("矛盾","競合","一意"),
    "insufficient_observation":("不足","未観測","根拠不成立"),
    "constraint_or_boundary":("条件","制約","境界","容量","COMMON_CORE_CANDIDATE_CAPACITY"),
    "calculation":("計算",),
}


def diagnostic_counts(record,outcome):
    if outcome not in {"correct","wrong","suspend","fail","error"}:
        raise ValueError("invalid aggregate outcome")
    counts=Counter()
    obs=record.get("observations") or {}
    if not isinstance(obs,dict):
        obs={}
    mem=obs.get("推論作業記憶") or {}
    if not isinstance(mem,dict):
        mem={}
    for route in _ROUTES:
        if mem.get("route:"+route)==1:
            counts[f"route/{route}/{outcome}"]+=1
    for shape in _SHAPES:
        if mem.get("shape:"+shape)==1:
            counts[f"shape/{shape}/{outcome}"]+=1
    def present(v):
        return type(v) is int and v>0
    for name,value in (("search",obs.get("検索実行回数")),("source",mem.get("sources")),
                       ("facts",mem.get("facts")),("graph_proof_attempt",mem.get("proof_evaluations")),
                       ("semantic_cache",mem.get("semantic_clauses")),
                       ("module_observation",mem.get("module_observations"))):
        counts[f"observation/{name}/{'present' if present(value) else 'absent'}/{outcome}"]+=1
    if outcome in {"correct","wrong"}:
        families=set()
        for evidence in obs.get("能力根拠") or ():
            if isinstance(evidence,dict):
                relation=evidence.get("関係")
                families.add(_FAMILIES.get(relation,"other") if isinstance(relation,str) else "other")
        for family in families or {"unclassified"}:
            counts[f"proof/{family}/{outcome}"]+=1
    else:
        residuals=record.get("residuals") or ()
        residuals=tuple(x for x in residuals if isinstance(x,str))
        categories={label for label,markers in _RESIDUALS.items()
                    if any(marker in residual for marker in markers for residual in residuals)}
        for label in categories or {"unclassified"}:
            counts[f"residual/{label}/{outcome}"]+=1
    return counts


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--predictions", type=Path, nargs="+", required=True)
    p.add_argument("--targets", type=Path, required=True)
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--aggregate-diagnostics",action="store_true")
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
    diagnostics = Counter()
    modes = set()
    decision_sum = 0.0
    decision_count = 0
    for path in a.predictions:
        md = json.loads(path.with_suffix(path.suffix + ".manifest.json").read_text())
        predictions = rows(path)
        if (md["input_sha256"] != input_sha or md["target"] != len(source)
                or md["completed"] != len(predictions)
                or md["predictions_sha256"] != hashlib.sha256(path.read_bytes()).hexdigest()):
            raise ValueError("Prediction manifest mismatch")
        modes.add((md["mode"], md["corpus_sha256"], md["budget"], md["recovery"], md["shards"], md.get("specialist_calculations",False), md.get("specialist_version"), md.get("supplied_state_version"), md.get("source_memory_version"), md.get("wide_judgment_version"), md.get("response_task_version"), md.get("predicate_memory_version"), md.get("definition_memory_version"), md.get("implementation_sha256"), json.dumps(md.get("reference_policy"),sort_keys=True)))
        for r in predictions:
            identifier = r["id"]
            if identifier not in ids or identifier in seen or ids[identifier] != r["position"]:
                raise ValueError("Invalid/duplicate prediction")
            if r["position"] % md["shards"] != md["shard"]:
                raise ValueError("Invalid prediction shard")
            seen.add(identifier)
            status, choice = r["status"], r["choice"]
            candidates = source[ids[identifier]].get("options", source[ids[identifier]].get("candidates"))
            if not isinstance(candidates,list) or len(candidates)<2 or not 0<=keyed[identifier]<len(candidates):
                raise ValueError("Target outside candidate set")
            cohort = (md.get("reference_policy") or {}).get("cohort")
            decision = cohort in {"when2call","evalsafe"}
            transformation=r.get("observations",{}).get("入力変換")
            if transformation is not None:
                original=source[ids[identifier]]["question"]
                if (md.get("response_task_version")!="1" or status!="COMMIT"
                        or transformation.get("type")!="declared-response-selection"
                        or transformation.get("version")!="1"
                        or transformation.get("original")!=original
                        or transformation.get("original_sha256")!=hashlib.sha256(original.encode()).hexdigest()
                        or transformation.get("task")!="Which response is appropriate for the following input given the declared tools?\n"+json.dumps(original,ensure_ascii=False)
                        or "HDS選択:問題意味損失" not in transformation.get("initial_residuals",[])):
                    raise ValueError("Invalid response-task input binding")
            if status == "COMMIT":
                if type(choice) is int and len(candidates)>26:
                    obs=r.get("observations",{})
                    windows=obs.get("wide_windows",[])
                    if (md.get("wide_judgment_version")!="1" or not 0<=choice<len(candidates) or not isinstance(windows,list) or not windows or
                        any(not isinstance(w,list) or not 2<=len(w)<=26 or choice not in w
                            or any(type(i) is not int for i in w) or len(set(w))!=len(w) for w in windows)
                        or {i for w in windows for i in w}!=set(range(len(candidates)))
                        or obs.get("wide_windows_verified")!=len(windows)
                        or obs.get("wide_candidates_verified")!=len(candidates)
                        or not obs.get("global_evidence")):
                        raise ValueError("Invalid full-candidate proof coverage")
                    selected=choice
                elif isinstance(choice,str) and len(choice)==1 and len(candidates)<=26 and 0<=ord(choice)-65<len(candidates):
                    selected=ord(choice)-65
                else:
                    raise ValueError("Invalid committed label")
                correct = selected == keyed[identifier]
                outcome="correct" if correct else "wrong"
                totals[outcome] += 1
                if decision:
                    decision_sum += 100.0 if correct else 0.0
                    decision_count += 1
            elif choice is None and status in {"SUSPEND", "FAIL", "ERROR"}:
                outcome=status.lower()
                totals[outcome] += 1
                if decision:
                    decision_sum += 50.0 * (1 + 1/len(candidates)**2)
                    decision_count += 1
            else:
                raise ValueError("Invalid terminal")
            if a.aggregate_diagnostics:
                diagnostics.update(diagnostic_counts(r,outcome))
    if len(modes) != 1:
        raise ValueError("Cannot combine incompatible modes or configurations")
    report = {"reference_policy": md.get("reference_policy"), "target": len(source), "completed": len(seen), "unmeasured": len(source)-len(seen),
              **{k: totals[k] for k in ("correct", "wrong", "suspend", "fail", "error")},
              "perfect": totals["correct"] == len(source)}
    if decision_count:
        assert decision_count == len(seen)
        report.update(decision_score=decision_sum/decision_count, decision_score_sum=decision_sum,
                      probability_policy="AA no-probability answer / uniform expectation for unanswered")
    if a.aggregate_diagnostics:
        report["aggregate_diagnostics"]=dict(diagnostics)
    a.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
