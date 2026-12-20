# SPDX-License-Identifier: Apache-2.0
"""Lossless lowering for explicitly delimited closed arithmetic expressions.

This is a compiler capability, not an answer-producing solver.  It emits the
existing MINIDORA calculation ABI. The HDS core schedules and executes it.
"""
import ast
from dataclasses import replace

from minidora.HDS構文化器_v1 import 公開HDSコンパイラ
from minidora.HDS候補検証契約 import HDS候補検証契約群
from minidora.計算中間表現 import 計算命令, 計算作用, 計算値
from .quantity_support import _NUMBER, _EXPRESSION, _number, _exact_expression


def arithmetic_instructions(question):
    match = _EXPRESSION.fullmatch(question)
    if match is None:
        return None
    expression=match[1].strip().replace("×","*").replace("÷","/")
    if len(expression)>160:
        return None
    try:
        tree=ast.parse(expression,mode="eval")
        if sum(1 for _ in ast.walk(tree))>48:
            return None
        commands=[]
        def emit(op, operands, source):
            key="expr:"+str(len(commands)+1)
            commands.append(計算命令(key,op.value,op,tuple(operands),出力住所=key,
                                      根拠=("expression:"+source,)))
            return 計算値.状態値(key)
        def lower(node):
            if isinstance(node,ast.Constant) and type(node.value) in {int,float}:
                literal=ast.get_source_segment(expression,node)
                if literal is None or not _NUMBER.fullmatch(literal):
                    raise ValueError("unlicensed numerical literal")
                exact=_number(literal)
                if exact is None or max(exact.numerator.bit_length(),exact.denominator.bit_length())>128:
                    raise ValueError("literal boundary")
                value=int(exact) if exact.denominator==1 else float(exact)
                return 計算値.即値(value)
            if isinstance(node,ast.UnaryOp) and type(node.op) in {ast.UAdd,ast.USub}:
                v=lower(node.operand)
                return v if isinstance(node.op,ast.UAdd) else emit(計算作用.減算,(計算値.即値(0),v),ast.get_source_segment(expression,node))
            if isinstance(node,ast.BinOp):
                ops={ast.Add:計算作用.加算,ast.Sub:計算作用.減算,ast.Mult:計算作用.乗算,ast.Div:計算作用.除算}
                if type(node.op) in ops:
                    return emit(ops[type(node.op)],(lower(node.left),lower(node.right)),ast.get_source_segment(expression,node))
            raise ValueError("unsupported arithmetic syntax")
        value=lower(tree.body)
        # Exact verifier bounds the expression and rejects zero division.
        if _exact_expression(question) is None:
            return None
        commands.append(計算命令("expr:result","結果",計算作用.設定,(value,),出力住所="結果",根拠=("complete expression",)))
        return tuple(commands)
    except (SyntaxError,ValueError,ArithmeticError,OverflowError):
        return None


class 能力HDSコンパイラ(公開HDSコンパイラ):
    def __init__(self, *args, web=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.web = web
        self._source_memory = None
        self._source_texts = frozenset()
        self._excluded_texts = frozenset()
        self.source_compilations = 0
        self.source_reuse = 0

    def 資料記憶接続(self, records, question, choices, memory):
        if memory is not None and not self.web:
            from .source_memory import 資料構文化記憶
            if not isinstance(memory,資料構文化記憶):
                raise TypeError("source-only compilation memory required")
            self._source_memory=memory
            self._excluded_texts=frozenset((question,*choices))
            self.資料記憶追加(records)

    def 資料記憶追加(self, records):
        # Called only for accepted original source records, not search
        # queries, candidate projections, generated reasoning or results.
        if self._source_memory is not None and not self.web:
            from minidora.hds入力参照境界 import HDS入力資料本文
            from .reasoning_memory import unscoped
            self._source_texts |= frozenset(HDS入力資料本文(r) for r in records
                                          if unscoped(r))-self._excluded_texts

    def _意味束(self, 入力, *, 前回結果=None, HDS履歴=(), 文脈=None):
        from minidora.HDS適合器 import HDS文脈
        parent=super()._意味束
        def produce():
            return parent(入力,前回結果=前回結果,HDS履歴=HDS履歴,文脈=文脈)
        # Preserve the two distinct compiler invocation contracts. Stateful
        # history, nonempty context and all non-source inputs use the original.
        if (self._source_memory is None or 入力 not in self._source_texts
                or 前回結果 is not None or HDS履歴 or
                (文脈 is not None and 文脈!=HDS文脈())):
            return produce()
        result,reused=self._source_memory.compile(入力,文脈 is None,produce)
        self.source_reuse+=int(reused)
        self.source_compilations+=int(not reused)
        return result

    def 問題コンパイル束(self, question, choices):
        bundle = super().問題コンパイル束(question, choices)
        if not self.web:
            return bundle
        from .formula_support import read_request
        from .support import _terms
        formula = read_request(question)
        self.formula_request = formula
        self.formula_query = None
        requests = []
        entire = " ".join(_terms(question))
        for request in bundle.参照観測要求:
            if formula is not None:
                wanted, _, values = formula
                # Formula search does not contain the input values or options.
                query = " ".join((wanted, *values.keys(), "equation", "units"))
                self.formula_query = query
            else:
                # Query projection is part of the Compiler contract, not
                # rewriting by the transport or an answer-selection module.
                # Only previously formed semantic context anchors are used.
                parts = list(request.外部文脈アンカー)
                parts += list(request.既知端点)
                if request.候補表層 is not None:
                    parts.append(request.候補表層)
                out = []
                for part in parts:
                    normalized = " ".join(_terms(part))
                    if not normalized or len(normalized)>180 or entire and entire in normalized:
                        continue
                    if len(normalized.split())>20:
                        continue
                    if normalized not in out:
                        out.append(normalized)
                query = " ".join(dict.fromkeys(" ".join(out).split()))[:240].strip()
                if not query or entire and entire in query:
                    # Leave an unprojectable request to the full-input guard.
                    query = request.外部検索表層
            requests.append(replace(request, 外部検索表層=query,
                                     provenance=(*request.provenance,"capability:web-query-projection")))
        requests = tuple(requests)
        return replace(bundle, 参照観測要求=requests,
                       候補検証契約=HDS候補検証契約群(bundle.意味IR,requests))

    def 計算降下(self,bundle):
        plan=super().計算降下(bundle)
        # No lowering from candidates, or incomplete quantity contracts.
        if bundle.数量計算契約.状態!="実行可能":
            return plan
        commands=arithmetic_instructions(bundle.意味IR.原文)
        if commands is None:
            return plan
        ir=replace(plan.計算IR,名称="算術",命令列=commands,出力住所="結果",
                   境界=(*plan.計算IR.境界,"closed-expression-grammar"),
                   検証=("expression structure preserved","independent rational verification"))
        return replace(plan,計算IR=ir,初期状態={},種別="算術",参照必須=False)
