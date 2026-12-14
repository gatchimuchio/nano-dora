# science-6r7 の観測と候補の確認

[English](OBSERVATION_R7.en.md) · [研究概要](../../../README.md) · [計測の読み方](../README.md)

[science-6r6](https://github.com/gatchimuchio/nano-dora/commit/205664621afffc8d598b851029d6f49227e76ff5) と [R7](https://github.com/gatchimuchio/nano-dora/tree/9c0247ac779a0d4ae885abc5b17cf1e0ffbe11f1) は、同じ凍結コアを使う。R7 の変更点は、最初に見えた標識の分布を、別の信号との重なりと区別する条件付きの候補判定である。標識が初めて見えたフレームに着目し、特定部位への局在が指定されていない可溶性標識を仮定する。発現開始時刻や別の信号の有無は未確定のまま残す。

## 新たな判定対象だけの直結測定

正規の diamond.csv とこのディレクトリ内の Python スクリプトを非公開の作業ディレクトリに置く。Python 3.12 環境に R7 をインストールし、そのディレクトリから次を実行する。

```bash
export PYTHONHASHSEED=0
python measure_observation_r7.py observation.private.json
python measure_observation_r7.py observation.private.json --report observation-summary.json
```

判定規則が候補を出した問すべてを対象とする。選択肢の全順列で判断対象と根拠の一致を確認し、通常の推論関数で新しく外部参照を取得する。全候補の判断後に別プロセスで採点する。

## 候補照合とコア復帰の診断

R6 と R7 の各環境で、`python seal_science6_delta_signatures.py r6.private.json` および `python seal_science6_delta_signatures.py r7.private.json` をそれぞれ実行する。R6 の署名には、空の参照と合成参照で検証した全件の記録が必要。ソースのハッシュだけを記載したファイルは使用できない。

```bash
python compare_r7_candidates.py r6.private.json r7.private.json comparison.json
```

R6 の対象限定測定で保存した台帳がある場合は、各環境で次を実行する。R7 に同梱したスクリプトを R6 および R7 のパッケージと組み合わせる。

```bash
python diagnose_r6_fallback.py /path/to/targeted-r6-fresh/terminal.private.json r6.private.json
```

診断は正答を参照せず、R6 で通常コアに戻った全件を一括で扱う。候補の形成、選択肢の読み取り、モジュールの採用を区別する。全数の LIVE スコアは算出しない。公開集計には個別の設問、解答や参照本文を含めない。
