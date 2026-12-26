# SPDX-License-Identifier: Apache-2.0
"""公開の選択判断API。判断の決定と停止をMINIDORAに委ねる。"""

from string import ascii_uppercase

from minidora.HDS構文化器_v1 import 公開HDSコンパイラ
from minidora.HDS選択継承循環 import 入力残差影成果名, 回答成果名, 現行結果成果名, 参照成果名
from .module_contract import 命題観測, 判断能力, 記憶判断能力, 資料判断能力
from .source_memory import 資料構文化記憶
from .support import 支援設定, 観測セッション, 文書参照供給器, 公開参照供給器, Web検索供給器
from minidora.HDS駆動コア import HDS駆動コア
from minidora.参照 import 参照記録

__all__ = ["入力不正", "判断", "支援設定", "文書参照供給器", "公開参照供給器", "Web検索供給器", "命題観測", "判断能力", "記憶判断能力", "資料判断能力", "資料構文化記憶"]


class 入力不正(ValueError):
    """nanoDoraの公開入力契約に違反した。"""


def _文字列(値, 箇所):
    if not isinstance(値, str) or not 値.strip():
        raise 入力不正(f"{箇所}には空でない文字列が必要")
    return 値


def _対象(値, 必須, 任意, 箇所):
    if not isinstance(値, dict):
        raise 入力不正(f"{箇所}はオブジェクトである必要がある")
    if 必須 - 値.keys() or 値.keys() - 必須 - 任意:
        raise 入力不正(f"{箇所}に必須項目の欠落または未対応項目がある")


def _参照群(資料群):
    if not isinstance(資料群, list) or len(資料群) > 64:
        raise 入力不正("資料は最大64件の配列である必要がある")
    既出 = set()
    結果 = []
    for 番号, 資料 in enumerate(資料群, 1):
        箇所 = f"資料[{番号}]"
        _対象(資料, {"識別子", "本文"}, {"題名", "出典"}, 箇所)
        識別子 = _文字列(資料["識別子"], f"{箇所}.識別子")
        if 識別子 in 既出:
            raise 入力不正("資料の識別子が重複している")
        既出.add(識別子)
        結果.append(参照記録(
            識別子=識別子,
            対象=_文字列(資料.get("題名", 識別子), f"{箇所}.題名"),
            内容=_文字列(資料["本文"], f"{箇所}.本文"),
            由来=_文字列(資料.get("出典", "利用者提供"), f"{箇所}.出典"),
            供給器="nanoDora固定入力",
        ))
    return tuple(結果)


def 判断(要求: dict, *, 科学モジュール: bool = False, 科学外部参照: bool = False, 支援: 支援設定 | None = None, _実行構成=None) -> dict:
    """原文・候補・資料を一件独立で処理し、最終採否と理由を返す。"""
    _対象(要求, {"問い", "候補"}, {"資料","形式"}, "要求")
    形式 = 要求.get("形式","choice")
    if 形式 not in ("choice","score","noul","yes_no"):
        raise 入力不正("未対応の回答形式")
    問い = _文字列(要求["問い"], "問い")
    候補 = 要求["候補"]
    if not isinstance(候補, list) or not 2 <= len(候補) <= len(ascii_uppercase):
        raise 入力不正("候補は2～26件の配列である必要がある")
    候補群 = tuple(_文字列(候補文, "候補") for 候補文 in 候補)
    参照群 = _参照群(要求.get("資料", []))

    if type(科学モジュール) is not bool:
        raise 入力不正("科学モジュールは真偽値")
    if type(科学外部参照) is not bool:
        raise 入力不正("科学外部参照は真偽値")
    if 科学外部参照 and (not 科学モジュール or 支援 is not None or _実行構成 is not None or "資料" in 要求):
        raise 入力不正("科学外部参照は科学モジュールの独立した公開実行設定")
    科学参照観測 = None
    構文化器 = 公開HDSコンパイラ()
    セッション = None
    登録作用 = None
    作業記憶 = None
    if 支援 is not None:
        if not isinstance(支援, 支援設定):
            raise 入力不正("支援には支援設定が必要")
        if 支援.外部通信 and "資料" in 要求:
            raise 入力不正("外部通信と利用者提供資料の混合は許可しない")
        if 支援.登録資料能力 and "資料" in 要求 and 支援.参照供給器 is not None:
            raise 入力不正("登録資料能力は提供資料のみを使用する")
        if 科学モジュール or _実行構成 is not None:
            raise 入力不正("コア主体の支援は旧専用実行経路と混合しない")
        from minidora.計算実行器 import 計算実行器
        from .arithmetic_compiler import 能力HDSコンパイラ
        構文化器 = 能力HDSコンパイラ(web=支援.外部通信)
        構文化器.資料記憶接続(参照群,問い,候補群,支援.資料構文化メモリ)
        コア = HDS駆動コア(HDSコンパイラ=構文化器, 最大作用回数=40)
        from minidora.能力状態差循環 import 標準能力模型核
        from .quantity_support import 観測演算器, 数量等価作用, _EXPRESSION
        束 = 構文化器.問題コンパイル束(問い, 候補群)
        from .fact_graph import proposition
        仮説群 = tuple(proposition(問い,c) for c in 候補群)
        セッション = 観測セッション(支援, 問い, (r.識別子 for r in 参照群),
                    formula_query=getattr(構文化器,"formula_query",None),
                    formula_request=getattr(構文化器,"formula_request",None),
                    hypotheses=仮説群 if all(仮説群) else (), compiler=構文化器) if 支援.参照供給器 is not None else None
        from .reasoning_memory import 推論作業記憶
        作業記憶 = セッション.memory if セッション is not None else 推論作業記憶()
        作業記憶.observe(参照群)
        演算 = (支援.演算器 if 支援.演算器 is not None else 計算実行器()) if 支援.計算 else None
        from .relationship_support import 外部関係作用, 事実結合作用, 提供資料共同作用, 提供資料関係作用, 専門数量作用, 関係採用証明
        from minidora.模型 import 候補共同参照作用, 参照関係寄与作用
        from .tool_support import observe_tools, ツール関係作用, _load
        標準 = 標準能力模型核()
        能力群 = list(標準.能力作用群)
        if セッション is not None:
            能力群 = [提供資料共同作用(セッション) if isinstance(a, 候補共同参照作用)
                        else 提供資料関係作用(セッション) if isinstance(a, 参照関係寄与作用)
                        else a for a in 能力群]
            能力群.append(外部関係作用(セッション, 候補群))
        宣言群 = observe_tools(問い, tuple((r.識別子, r.内容) for r in 参照群))
        # An explicitly supplied empty inventory is meaningful only for
        # a structured call question. An absent materials field is not.
        宣言適用 = bool(宣言群) or (宣言群 == {} and "資料" in 要求 and any(
            isinstance(_load(c),dict) and set(_load(c))=={"name","arguments"} for c in 候補群))
        from .clause_support import 空所関係作用
        from .document_support import 文書項目作用
        from .formula_support import 参照式演算作用
        式作用 = 参照式演算作用(問い, 候補群, 参照群, セッション) if 支援.計算 else None
        式適用 = 式作用 is not None and 式作用.request is not None
        from .logic_memory import 論理記憶作用
        論理作用 = 論理記憶作用(問い, 候補群, 参照群, セッション)
        文書作用 = 文書項目作用(問い, 候補群, 参照群)
        空所作用 = 空所関係作用(問い, 候補群, 参照群, セッション)
        グラフ適用 = all(仮説群)
        from .semantic_memory import 意味関係記憶作用, semantic_query
        意味作用 = 意味関係記憶作用(問い, 候補群, 参照群, セッション)
        意味適用 = 意味作用.applicable and not (宣言適用 or グラフ適用 or 空所作用.applicable or 文書作用.applicable or 論理作用.applicable or 式適用)
        from .definition_memory import 定義関係記憶作用
        定義作用 = 定義関係記憶作用(問い, 候補群, 参照群, セッション, 作業記憶)
        定義適用 = 定義作用.applicable and not 宣言適用
        from .statement_reasoning import 命題選択作用
        命題作用 = 命題選択作用(問い, 候補群, 参照群, セッション, 作業記憶)
        命題適用 = 命題作用.applicable and not (
            宣言適用 or グラフ適用 or 空所作用.applicable or 文書作用.applicable or 論理作用.applicable
            or 式適用 or 意味適用 or 定義適用)
        if 命題適用 and セッション is not None and 命題作用.request.query:
            セッション.semantic_query = 命題作用.request.query
        from .role_frames import 意味役割作用
        役割作用 = 意味役割作用(問い, 候補群, 参照群, セッション)
        役割適用 = 役割作用.applicable and not (宣言適用 or 式適用 or 論理作用.applicable)
        if (役割適用 and セッション is not None and not
                (グラフ適用 or 定義適用 or 意味適用 or 命題適用 or 文書作用.applicable or 空所作用.applicable)):
            セッション.semantic_query = 役割作用.request.query
        if 定義適用 and セッション is not None and not 式適用 and not グラフ適用:
            セッション.semantic_query = 定義作用.request.query
            セッション.definition_request = 定義作用.request
        if グラフ適用 and セッション is not None and not 式適用:
            from .fact_graph import graph_query
            セッション.semantic_query = graph_query(仮説群)
        if 意味適用 and セッション is not None and not 定義適用:
            セッション.semantic_query = semantic_query(意味作用.hypotheses)
            セッション.memory.semantic_hypotheses = 意味作用.hypotheses
        from .discourse_reasoning import 文脈前提作用
        文脈作用 = 文脈前提作用(問い, 候補群, 参照群, セッション)
        文脈適用 = 文脈作用.applicable and not (宣言適用 or グラフ適用 or 空所作用.applicable
            or 文書作用.applicable or 論理作用.applicable or 式適用 or 意味適用 or 定義適用 or 命題適用 or 役割適用)
        if 文脈適用 and セッション is not None and 文脈作用.request.query:
            セッション.semantic_query = 文脈作用.request.query
        if 宣言適用 or グラフ適用 or 空所作用.applicable or 文書作用.applicable or 論理作用.applicable or 式適用 or 意味適用 or 定義適用 or 命題適用 or 役割適用 or 文脈適用:
            # Typed declarations and explicit propositions require their own
            # relational observations, not lexical co-occurrence scoring.
            能力群 = [a for a in 能力群 if not isinstance(a, (候補共同参照作用, 提供資料共同作用, 参照関係寄与作用, 提供資料関係作用))]
            if グラフ適用 or 空所作用.applicable or 文書作用.applicable or 論理作用.applicable or 式適用 or 意味適用 or 定義適用 or 命題適用 or 役割適用 or 文脈適用:
                能力群 = [a for a in 能力群 if not isinstance(a, 外部関係作用)]
            if 宣言適用:
                能力群.append(ツール関係作用(問い, 宣言群, 候補群))
        if not 宣言適用:
            能力群.append(事実結合作用(問い, 候補群, 参照群, セッション))
            if 空所作用.applicable:
                能力群.append(空所作用)
            if 文書作用.applicable:
                能力群.append(文書作用)
            if 論理作用.applicable:
                能力群.append(論理作用)
            if 意味適用:
                能力群.append(意味作用)
            if 定義適用:
                能力群.append(定義作用)
            if 命題適用:
                能力群.append(命題作用)
            if 役割適用:
                能力群.append(役割作用)
            if 文脈適用:
                能力群.append(文脈作用)
        from .reference_comparison import 資料比較作用
        比較作用 = 資料比較作用(問い, 候補群, 参照群, セッション)
        比較適用 = 比較作用.applicable and not (宣言適用 or 式適用 or 論理作用.applicable)
        if 比較適用:
            比較作用.previous = tuple(a for a in 能力群 if isinstance(a, (
                事実結合作用, 空所関係作用, 文書項目作用, 論理記憶作用,
                意味関係記憶作用, 定義関係記憶作用, 命題選択作用,
                意味役割作用, 文脈前提作用)))
            if セッション is not None and not 支援.外部通信 and type(支援.参照供給器) is 文書参照供給器:
                from .source_frame_index import projections
                セッション.frame_projections=list(projections(比較作用.module,比較作用.request))
            if セッション is not None and not セッション.semantic_query:
                queries = 比較作用.queries
                if len(queries)>1 and not 支援.外部通信:
                    セッション.record_queries = list(queries)
                elif queries:
                    セッション.semantic_query = queries[0]
            # Typed reference proofs are distinct from lexical similarity.
            # Only an exact new request enters this path.
            能力群 = [a for a in 能力群 if not isinstance(a, (候補共同参照作用,
                提供資料共同作用, 参照関係寄与作用, 提供資料関係作用, 外部関係作用))]
            能力群.append(比較作用)
        専門作用 = None
        if 式適用 and not 宣言適用:
            能力群.append(式作用)
        elif 支援.計算:
            専門作用 = 専門数量作用(束, 問い, 候補群)
            能力群.append(専門作用)
        if 演算 is not None and _EXPRESSION.fullmatch(問い) is not None:
            try:
                計画 = 構文化器.計算降下(束)
            except (ValueError, TypeError):
                計画 = None
            if 計画 is not None:
                演算 = 観測演算器(演算)
                能力群.append(数量等価作用(演算, 計画, 問い, 束.数量計算契約))
        # An explicit supplied state (including an empty inventory) is the
        # boundary of document readers; it is never mixed with retrieval.
        if 支援.登録資料能力 and "資料" in 要求 and not 支援.外部通信 and 支援.参照供給器 is None:
            from .module_contract import 資料能力観測作用, 能力整合作用
            登録作用 = 資料能力観測作用(問い, 候補群, 支援.登録資料能力, 作業記憶, 束, 参照群, 形式, 構文化器)
            # Even when the reader has no proof, lexical overlap cannot
            # stand in for documentary evidence. Keep native typed actions.
            登録作用.observations()
            能力群 = [a for a in 能力群 if not isinstance(a, (候補共同参照作用, 提供資料共同作用, 参照関係寄与作用, 提供資料関係作用))]
            能力群 = [能力整合作用((*能力群,登録作用),登録作用)]
        elif 支援.登録能力 and not 宣言適用 and not 参照群:
            from .module_contract import 能力観測作用, 能力整合作用
            登録作用 = 能力観測作用(問い, 候補群, 支援.登録能力, 作業記憶, 束)
            # No benchmark identity participates in the condition.
            # Closed inventories/supplied document questions stay isolated.
            if 登録作用.observations() or 登録作用.conflict:
                # Neither native lexical score nor legacy auxiliary
                # reasoning may override a checked module observation.
                能力群 = [a for a in 能力群 if not isinstance(a, (候補共同参照作用, 提供資料共同作用, 参照関係寄与作用, 提供資料関係作用))]
                能力群 = [能力整合作用((*能力群,登録作用),登録作用)]
            else:
                登録作用 = None
        模型 = type(標準)(標準.関係群, 形成済み関係群=標準.形成済み関係群, 能力作用群=tuple(能力群))
        実行 = コア.選択実行(
            問い, 候補群, 初期参照=参照群, 参照供給器=セッション,
            計算実行器_=演算, 模型核=模型, カーネル正本=束,
            既存能力継承=not (登録作用 is not None or 宣言適用 or グラフ適用 or 空所作用.applicable or 文書作用.applicable or 論理作用.applicable or 式適用 or 意味適用 or 定義適用 or 命題適用 or 役割適用 or 文脈適用 or 比較適用),
            最大回復回数=支援.最大回復回数,
            拡張採用証明=関係採用証明 if セッション is not None else None,
        )
        # Post-judgment aggregate diagnostics only. This records capability
        # applicability/proof availability after adoption is already sealed.
        # No question, candidate, reference content or gold enters these keys.
        routes = {
            "tool": 宣言適用, "graph": グラフ適用, "semantic": 意味適用,
            "definition": 定義適用, "formula": 式適用, "statement": 命題適用,
            "statement_parsed": 命題作用.applicable, "frame_parsed": 役割作用.applicable, "frame": 役割適用,
            "discourse_parsed": 文脈作用.applicable, "discourse": 文脈適用,
            "reference_comparison": 比較適用,
            "logic": 論理作用.applicable, "document": 文書作用.applicable,
            "blank": 空所作用.applicable,
            "registered_document": 登録作用 is not None and bool(支援.登録資料能力),
            "registered_calculation": 登録作用 is not None and bool(支援.登録能力) and not bool(支援.登録資料能力),
            "quantity_proof": bool(専門作用 is not None and 専門作用.observations),
            "affine_proof": bool(専門作用 is not None and 専門作用.observations and
                                  any(o.law == "affine_linear_constraints" for o in 専門作用.observations)),
        }
        for name, active in routes.items():
            if active:
                作業記憶.metrics["route:"+name] += 1
        if not any(v for k,v in routes.items() if not k.endswith("_parsed")):
            作業記憶.metrics["route:unrecognized"] += 1
        from .input_shape import shapes
        for category in shapes(問い,候補群,形式):
            作業記憶.metrics["shape:"+category] += 1
    elif 科学外部参照:
        from .live_science import execute_live_science
        実行, 科学参照観測 = execute_live_science(構文化器, 問い, 候補群)
    elif _実行構成 is None:
        型 = HDS駆動コア
        if 科学モジュール:
            from .scientific import ScientificCore
            型 = ScientificCore
        コア = 型(HDSコンパイラ=構文化器)
        実行 = コア.選択実行(問い, 候補群, 初期参照=参照群)
    else:
        実行 = _実行構成(構文化器, 問い, 候補群, 参照群)
    成果 = 実行.状態.成果辞書()
    現行 = 成果.get(現行結果成果名)
    状態 = 実行.終端.value
    if 状態 not in {"COMMIT", "SUSPEND", "FAIL"}:
        raise RuntimeError("MINIDORAから未知の終端が返った")
    採用 = None
    if 状態 == "COMMIT":
        ラベル = 成果.get(回答成果名)
        if not isinstance(ラベル, str) or ラベル not in tuple(ascii_uppercase[:len(候補群)]):
            raise RuntimeError("MINIDORAの採用ラベルが候補に対応しない")
        番号 = ascii_uppercase.index(ラベル)
        採用 = {"ラベル": ラベル, "本文": 候補群[番号]}
    応答 = {
        "状態": 状態,
        "採用": 採用,
        "理由": list(dict.fromkeys((*実行.理由, *getattr(現行, "理由", ())))),
        "残差": sorted(実行.状態.残差),
    }
    if 支援 is not None:
        模型結果 = getattr(現行, "MINIDORA模型結果", None)
        支援根拠 = []
        for row in getattr(模型結果, "候補差", ()):
            if 採用 is not None and row.候補ID == 採用["ラベル"]:
                支援根拠 = [{"関係": item.関係名, "差": item.差, "根拠": list(item.根拠)}
                            for item in row.寄与 if item.関係名.startswith("参照関係寄与:") and item.差 > 0]
        応答["支援観測"] = {
            "能力根拠": 支援根拠,
            "検索実行回数": セッション.calls if セッション is not None else 0,
            "検索状態": dict(セッション.events) if セッション is not None else {},
            "推論作業記憶": 作業記憶.snapshot() if 作業記憶 is not None else {},
            "資料構文化記憶": {"compiled":構文化器.source_compilations,"reused":構文化器.source_reuse},
            "参照": [{"識別子": r.識別子, "由来": r.由来, "供給器": r.供給器}
                    for r in 成果.get(参照成果名, ())],
        }
    if 科学参照観測 is not None:
        応答["科学外部参照観測"] = 科学参照観測
    if 科学モジュール:
        from .scientific import PROOF
        応答["科学計算根拠"] = 成果.get(PROOF) if 状態 == "COMMIT" else None
        if 応答["科学計算根拠"] is not None and (影 := 成果.get(入力残差影成果名)):
            応答["未解のまま保持した入力残差"] = list(影)
    return 応答
