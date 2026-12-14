# SPDX-License-Identifier: Apache-2.0
"""公開の選択判断API。判断の決定と停止をMINIDORAに委ねる。"""

from string import ascii_uppercase

from minidora.HDS構文化器_v1 import 公開HDSコンパイラ
from minidora.HDS選択継承循環 import 入力残差影成果名, 回答成果名, 現行結果成果名
from minidora.HDS駆動コア import HDS駆動コア
from minidora.参照 import 参照記録

__all__ = ["入力不正", "判断"]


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


def 判断(要求: dict, *, 科学モジュール: bool = False, _実行構成=None) -> dict:
    """原文・候補・資料を一件独立で処理し、最終採否と理由を返す。"""
    _対象(要求, {"問い", "候補"}, {"資料"}, "要求")
    問い = _文字列(要求["問い"], "問い")
    候補 = 要求["候補"]
    if not isinstance(候補, list) or not 2 <= len(候補) <= len(ascii_uppercase):
        raise 入力不正("候補は2～26件の配列である必要がある")
    候補群 = tuple(_文字列(候補文, "候補") for 候補文 in 候補)
    参照群 = _参照群(要求.get("資料", []))

    if type(科学モジュール) is not bool:
        raise 入力不正("科学モジュールは真偽値")
    構文化器 = 公開HDSコンパイラ()
    if _実行構成 is None:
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
    if 科学モジュール:
        from .scientific import PROOF
        応答["科学計算根拠"] = 成果.get(PROOF) if 状態 == "COMMIT" else None
        if 応答["科学計算根拠"] is not None and (影 := 成果.get(入力残差影成果名)):
            応答["未解のまま保持した入力残差"] = list(影)
    return 応答
