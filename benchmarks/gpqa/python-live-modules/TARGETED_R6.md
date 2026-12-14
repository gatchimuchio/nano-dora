# science-6r6 の未正解分だけを再測定する

[English](TARGETED_R6.en.md) · [研究概要](../../../README.md) · [計測の読み方](../README.md)

前の全数実行で誤答または保留だった問いをすべて対象にする。前の全数実行は science-6r4 の直結版を使う。母集団を切り出す処理と実行後の採点処理を、推論とは別のプロセスに置いた。

## 使い方

Linux と Python 3.12 を使う。正規の `diamond.csv` と、science-6r4 の直結実行で保存した非公開の台帳が必要。台帳がない場合は、本リポジトリの science-6r4 版で [直結実行](../../../docs/PYTHON_SCIENTIFIC_MODULES.md#science-6r4) を行って台帳を作る。外部参照が変化するため、新しい台帳で抽出する件数は今回の18件と異なる場合がある。

次に [science-6r6](https://github.com/gatchimuchio/nano-dora/tree/205664621afffc8d598b851029d6f49227e76ff5) の 0.2.0b10 をインストールし、`benchmarks/gpqa/python-live-modules` に正規の CSV を置く。以下はそのディレクトリで実行する。作業用出力はリポジトリ外に置く。実行器は同じディレクトリの `science6r6-final-preflight-blind-seal.json` から `identity.source_sha256` だけを参照する。ここでは公開集計からその項目を取り出し、実行時のソースの照合に使う。事前照合の個票は不要。

```bash
export PYTHONHASHSEED=0
export PYTHONPATH="$(python -c 'import nanodora,pathlib; print(pathlib.Path(nanodora.__file__).resolve().parent.parent)')"
OLD=/path/to/science6r4-direct-fresh-live/direct-verdict.private.json
NEW=/path/to/targeted-r6-fresh
python - <<'PYTHON'
import json
from pathlib import Path
source = Path("../2026-12-14-python-science6r6-COVERAGE-PREFLIGHT.json")
pin = Path("science6r6-final-preflight-blind-seal.json")
identity = json.loads(source.read_text(encoding="utf-8"))["identity"]
if pin.exists():
    if json.loads(pin.read_text(encoding="utf-8"))["identity"] != identity:
        raise SystemExit("Source identity mismatch")
else:
    with pin.open("x", encoding="utf-8") as f:
        json.dump({"identity": identity}, f)
PYTHON
python targeted_r6_score.py "$OLD" "$NEW"
python targeted_r6_run.py "$NEW"
python targeted_r6_score.py "$OLD" "$NEW" --report "$NEW/report.json"
```

1. 前回の実行台帳の来歴を確認して、対象入力のハッシュだけを抽出する。
2. 従来の run_modules_live.infer を呼び出し、各問で新しく外部参照を取得する。コア単体とモジュール有効時は、同じ参照と入力を共有する。対象の順番と選択肢のシャッフルは全数実行と同じにする。正答、前回の選択、設問番号は推論関数に渡さない。
3. 全対象の終端がそろった場合にだけ、別プロセスで正解と照合する。候補の出所、前回の終端、実行失敗、誤答、保留を分ける。

中断後、`targeted_r6_run.py` の実行コマンドに --resume を付けて再開できる。対象の変更、実装の差し替え、既存の完了済み測定や別実行の使い回しを禁止する。実行前後の台帳、個別の解答、データセット、参照本文は同梱しない。

開発中に出題と候補の形式および正誤の情報を確認した。規則の中には選択肢の中から一つを選ぶための条件付き近似も含まれる。対象限定の測定から全198問の正答数を算出しない。
