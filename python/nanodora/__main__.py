# SPDX-License-Identifier: Apache-2.0

import argparse
import json
from pathlib import Path
import sys

from . import 入力不正, 判断, 支援設定, 公開参照供給器, 文書参照供給器
from minidora.参照 import 参照記録


def _一意項目(項目):
    結果 = {}
    for 名前, 値 in 項目:
        if 名前 in 結果:
            raise 入力不正("JSONの項目名が重複している")
        結果[名前] = 値
    return 結果


def _不正定数(_値):
    raise 入力不正("JSONに非有限の数値は使えない")


def _実行(入力, 出力, *, 科学モジュール=False, 科学外部参照=False, 科学プロファイル="general", 支援=None):
    異常 = False
    for 行 in 入力:
        if not 行.strip():
            continue
        try:
            要求 = json.loads(行, object_pairs_hook=_一意項目, parse_constant=_不正定数)
            応答 = 判断(要求, 科学モジュール=科学モジュール, 科学外部参照=科学外部参照, 科学プロファイル=科学プロファイル, 支援=支援)
        except (入力不正, json.JSONDecodeError) as 例外:
            応答 = {"状態": "ERROR", "種別": "INVALID_INPUT", "理由": str(例外)}
        if 応答["状態"] in {"ERROR", "FAIL"}:
            異常 = True
        出力.write(json.dumps(応答, ensure_ascii=False, allow_nan=False) + "\n")
    return int(異常)


def main():
    parser = argparse.ArgumentParser(description="ミニドラの選択判断をUTF-8 JSONLで実行")
    parser.add_argument("--scientific-modules", action="store_true", help="検証付き科学計算モジュールを有効化")
    parser.add_argument("--science-profile", choices=("general", "development"), default="general", help="developmentは履歴再現専用")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--capabilities", action="store_true", help="コア能力経路（資料・計算）")
    group.add_argument("--corpus", type=Path, help="独立資料JSONL（id,title,text,source）")
    group.add_argument("--live-reference", action="store_true", help="外部検索を明示許可（公開情報のみ）")
    parser.add_argument("file", nargs="?", type=Path, help="省略時は標準入力")
    args = parser.parse_args()
    支援 = None
    科学外部参照 = args.scientific_modules and args.live_reference
    if args.capabilities or args.corpus or (args.live_reference and not 科学外部参照):
        if args.scientific_modules:
            parser.error("legacy scientific route and core capabilities are separate")
        provider = None
        if args.corpus:
            with args.corpus.open(encoding="utf-8") as corpus:
                provider = 文書参照供給器(参照記録(
                    row["id"],row["title"],row["text"],row["source"],"caller corpus"
                ) for row in (json.loads(line) for line in corpus if line.strip()))
        elif args.live_reference:
            provider = 公開参照供給器()
        支援 = 支援設定(provider, 外部通信=args.live_reference)
    sys.stdout.reconfigure(encoding="utf-8")
    if args.file is not None:
        with args.file.open(encoding="utf-8-sig") as 入力:
            return _実行(入力, sys.stdout, 科学モジュール=args.scientific_modules, 科学外部参照=科学外部参照, 科学プロファイル=args.science_profile, 支援=支援)
    sys.stdin.reconfigure(encoding="utf-8-sig")
    return _実行(sys.stdin, sys.stdout, 科学モジュール=args.scientific_modules, 科学外部参照=科学外部参照, 科学プロファイル=args.science_profile, 支援=支援)


if __name__ == "__main__":
    raise SystemExit(main())
