# SPDX-License-Identifier: Apache-2.0
"""Observation relationships for HDS, independent of benchmark identity.

Retrieval ranking is not entailment. The fetched evidence path uses explicit
subject/predicate/object binding, including polarity and conditional scope.
No answer label or selection leaves the relation evaluator.
"""
from dataclasses import replace
import re
from minidora.能力作用則 import 証拠状態照合
from minidora.模型 import 関係寄与, _照合対象関係, 候補共同参照作用, 参照関係寄与作用
from .quantity_laws import quantity_observations, _candidates

# English grammatical forms; no domain entities or facts.
_ARTICLE = re.compile(r"^(?:a|an|the)\s+", re.I)
_CONDITION = re.compile(r"\b(?:if|unless|when|while|may|might|could|would|should|"
                        r"usually|sometimes|formerly|previously|not necessarily|"
                        r"according to|hypothetically|suppose)\b", re.I)
_COPULA_QUESTION = re.compile(r"^(?:what|which(?:\s+\w+)?)\s+(?:is|are)\s+(?P<obj>[^?]+)\?$", re.I)
_SUBJECT_QUESTION = re.compile(r"^which\s+[\w-]+\s+(?P<verb>has|have|contains|contain|includes|include)\s+(?P<obj>[^?]+)\?$", re.I)
_CLAUSE = re.compile(r"^(?P<subj>.+?)\s+(?P<verb>is|are|has|have|contains|contain|includes|include)\s+(?P<obj>.+)$", re.I)


def _phrase(text):
    return re.sub(r"\s+", " ", _ARTICLE.sub("", text.strip())).casefold()


def _verb(raw):
    return {"are": "is", "have": "has", "contain": "contains", "include": "includes"}.get(raw.casefold(), raw.casefold())


def _object(raw, verb):
    value = _phrase(raw)
    if verb in {"has", "contains", "includes"}:
        # An explicit cardinality and apposition may refine a plural noun.
        # Do not discard cardinality from the question or from a comparison
        # asking for a number. Only the narrow appositive form is licensed.
        m = re.fullmatch(r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+([\w-]+s),\s*(.+)", value)
        if m:
            value = m[1] + " " + m[2]
    return value


def _clause_witness(question, candidate, reference):
    """Exact syntactic binding supplement for simple atomic wh-questions."""
    if _CONDITION.search(question) or re.search(r"\b(?:not|except|least|false|incorrect)\b", question, re.I):
        return frozenset()
    q = _SUBJECT_QUESTION.fullmatch(question.strip()) or _COPULA_QUESTION.fullmatch(question.strip())
    if not q or not re.fullmatch(r"[\w -]{1,100}", candidate):
        return frozenset()
    groups = q.groupdict()
    verb = _verb(groups.get("verb", "is"))
    target = _phrase(groups["obj"])
    name = _phrase(candidate)
    supports = set()
    for sentence in re.split(r"(?<=[.!?])\s+|[\r\n]+", reference):
        sentence = sentence.strip().rstrip(".")
        if not sentence or _CONDITION.search(sentence):
            continue
        m = _CLAUSE.fullmatch(sentence)
        if not m or _verb(m["verb"]) != verb:
            continue
        sub, raw = _phrase(m["subj"]), m["obj"]
        negative = bool(re.match(r"not\s+", raw, re.I))
        raw = re.sub(r"^not\s+", "", raw, flags=re.I)
        obj = _object(raw, verb)
        target_object = _phrase(target)
        # The inverted copular formulation is equivalent only for a definite
        # identification ("the capital of X is Y"), not class membership.
        inverted = verb == "is" and groups["obj"].lower().startswith("the ") and sub == target_object and obj == name
        if (sub == name and obj == target_object) or inverted:
            supports.add(-1 if negative else 1)
    return frozenset(supports)


from .reasoning_memory import unscoped as _unscoped


class 外部関係作用:
    名称 = "参照関係寄与:外部明示関係"

    def __init__(self, session, original_candidates):
        self.session = session
        self.original_candidates = tuple(original_candidates)

    def 評価群(self, context, candidates):
        refs = tuple(ref for ref in context.参照状態
                     if ref.証拠利用可 and ref.識別子 in self.session.observed_ids
                     and _unscoped(self.session.records_by_id.get(ref.識別子)))
        if not refs:
            return {}
        reverse = "選択意図=反転" in context.条件
        results = {}
        atomic = bool(_SUBJECT_QUESTION.fullmatch(context.現在.表層.strip()) or
                      _COPULA_QUESTION.fullmatch(context.現在.表層.strip()))
        # The core also evaluates localized views. A fragment must not hide
        # conflicting clauses or alternative supported hypotheses in the full
        # documents. All original retrieved records are checked here.
        if atomic:
            signs_by_text = {
                candidate: frozenset(sign for record in self.session.records_by_id.values()
                                     if _unscoped(record)
                                     for sign in _clause_witness(context.現在.表層, candidate, record.内容))
                for candidate in self.original_candidates
            }
            if any(len(v)>1 for v in signs_by_text.values()) or sum(((-1 if reverse else 1) in signs_by_text[c]) for c in self.original_candidates) != 1:
                return {}
        for cid, candidate in candidates:
            if not candidate.証拠利用可:
                continue
            targets = _照合対象関係(context, candidate)
            signs = set()
            witnesses = []
            for ref in refs:
                if not ref.表層再解析可:
                    continue
                original = self.session.records_by_id.get(ref.識別子)
                witness = _clause_witness(context.現在.表層, candidate.表層, original.内容 if original else ref.表層)
                # Atomic questions require explicit binding. Native relations
                # are admitted for other forms only with preserved scope and
                # predicate identity, never a partial predicate intersection.
                if not atomic and not _CONDITION.search(ref.表層):
                    observed = tuple(x for x in ref.関係構造
                                     if any(x.述語 == t.述語 for t in targets))
                    state = 証拠状態照合(targets, observed)
                    if state.完全支持 or state.矛盾:
                        signs.add(1)
                    if state.反証 or state.矛盾:
                        signs.add(-1)
                    if state.完全支持 or state.反証 or state.矛盾:
                        witnesses.append(ref.識別子)
                if witness:
                    signs.update(witness)
                    witnesses.append(ref.識別子)
            # Do not discard contradiction, or allow another candidate's
            # positive witness to hide it.
            if len(signs) > 1:
                return {}
            if signs:
                sign = next(iter(signs))
                results[cid] = 関係寄与(self.名称, -sign if reverse else sign,
                                      tuple(sorted(set(witnesses))))
        if sum(item.差 > 0 for item in results.values()) != 1:
            return {}
        return results


class 事実結合作用:
    """Consume source-bound fact graphs as one capability of the core model."""
    名称 = "参照関係寄与:事実結合"

    def __init__(self, question, original_candidates, supplied_records, session=None):
        self.question = question
        self.original_candidates = tuple(original_candidates)
        self.session = session
        from .reasoning_memory import 推論作業記憶
        self.memory = session.memory if session is not None else 推論作業記憶()
        self.memory.observe(supplied_records)

    def 評価群(self, context, candidates):
        from .fact_graph import proposition
        if context.現在.表層 != self.question:
            return {}
        hypotheses = [proposition(self.question,c) for c in self.original_candidates]
        if not all(hypotheses):
            return {}
        # Reuse intermediate proofs until observations change. Contradiction
        # checks see all originals; candidate evidence still respects the core
        # active-reference boundary.
        allowed = {r.識別子 for r in context.参照状態 if r.証拠利用可}
        proofs=[self.memory.prove(p) for p in hypotheses]
        # Unresolved contradictions and ambiguous supported alternatives
        # remain open. Every element of a proof carries original provenance.
        if any(p.supported and p.contradicted for p in proofs) or sum(bool(p.supported) for p in proofs)!=1:
            return {}
        result={}
        for cid, candidate in candidates:
            p=proposition(self.question,candidate.表層)
            if p is None or not candidate.証拠利用可:
                continue
            proof=self.memory.prove(p,allowed)
            if proof.supported:
                result[cid]=関係寄与(self.名称,1,tuple(f"{f.source}: {f.span}" for f in proof.supported))
            elif proof.contradicted:
                result[cid]=関係寄与(self.名称,-1,tuple(f"{f.source}: {f.span}" for f in proof.contradicted))
        return result


class 提供資料共同作用:
    """Retain legacy local-data matching, never rank external search hits as proof."""
    名称 = "候補共同参照"

    def __init__(self, session):
        self.session = session
        self.original = 候補共同参照作用()

    def _local(self, context):
        return replace(context, 参照状態=tuple(ref for ref in context.参照状態
                       if ref.識別子 not in self.session.observed_ids))

    def 評価群(self, context, candidates):
        return self.original.評価群(self._local(context), candidates)

    def 再評価群(self, context, candidates, round_index):
        return self.original.再評価群(self._local(context), candidates, round_index)


class 提供資料関係作用:
    """Native direct relation scoring must not bypass external witnesses."""
    名称 = "参照関係寄与"

    def __init__(self, session):
        self.session = session
        self.original = 参照関係寄与作用()

    def 評価(self, context, candidate):
        local = replace(context, 参照状態=tuple(ref for ref in context.参照状態
                        if ref.識別子 not in self.session.observed_ids))
        return self.original.評価(local, candidate)


class 専門数量作用:
    """A core-model action computes a value first, then evaluates equality."""
    名称 = "参照関係寄与:専門数量"

    def __init__(self, kernel, question, original_candidates=()):
        self.kernel = kernel
        self.question = question
        self.original_candidates = tuple(original_candidates)
        self.observations = None

    def 評価群(self, context, candidates):
        if context.現在.表層 != self.question:
            return {}
        if self.observations is None:
            self.observations = quantity_observations(self.kernel, self.question)
        if not self.observations:
            return {}
        if any(obs.law=="affine_linear_constraints" for obs in self.observations):
            # A narrowed HDS view may not hide an equivalent numerical
            # alternative. Audit the entire original set for this proof.
            if not self.original_candidates or sum(all(
                    _candidates((text,),obs.value,obs.display_unit,obs.target)
                    for obs in self.observations) for text in self.original_candidates)!=1:
                return {}
        matches = {}
        for cid, candidate in candidates:
            if all(_candidates((candidate.表層,), obs.value, obs.display_unit, obs.target)
                   for obs in self.observations):
                trace = tuple(x for obs in self.observations
                              for x in (f"{obs.law}:{obs.value} {obs.target.si}", *obs.trace))
                matches[cid] = 関係寄与(self.名称, 1, trace)
        return matches if len(matches) == 1 else {}


def 関係採用証明(before, after):
    """For acquired evidence, positive relational support must be unique."""
    model = after.MINIDORA模型結果
    if model is None:
        return False
    supported = []
    for row in model.候補差:
        if any(item.差 > 0 and item.関係名 in {
            外部関係作用.名称, 事実結合作用.名称, "参照関係寄与:空所実証", 専門数量作用.名称, "参照関係寄与:数量等価", "参照関係寄与:参照式演算", "参照関係寄与:論理記憶", "参照関係寄与:意味関係記憶", "参照関係寄与:定義関係記憶", "参照関係寄与:複合命題証明", "参照関係寄与:明示意味役割", "参照関係寄与:文脈前提証明", "参照関係寄与:資料比較証明", "参照関係寄与:登録能力整合"
        } for item in row.寄与):
            supported.append(row.候補ID)
    return supported == [after.回答ラベル]
