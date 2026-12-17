# MMLU-Pro | HDS コア単体の継続計測

**引継ぎ時点は 12,032 問中 1,878 問を保存済み、未処理は 10,154 問。**
2026-12-16 13:08:27 JST の記録。固定した出題順の先頭から連続して採点できたのは
1,722 問で、正解は 181 問（10.5110%）。並列処理で先に確定した残り 156 問も保存している。
これは途中経過であり、全問のスコアは未確定。

| 保存された判断の由来 | 件数 |
| --- | ---: |
| 先行比較で科学モジュールを無効にした側の判断 | 839 |
| コア単体で追加した判断 | 1,039 |
| 合計 | 1,878 |

## Codex への引継ぎ

1. 元の実行者が保存した `nano-dora_MMLU-Pro_CORE_LIVE.zip`（第13版、1,482,338 バイト）を、作業ディレクトリの外に用意する。添付またはアクセス可能な保存済みファイルから取得する。ZIP 本体はこのリポジトリに含まれない。入手できない場合は再測定を始めず、元の ZIP を要求する。
2. Linux または WSL で Bash、Git、Python **3.12.16**（venv、pip を含む）を用意する。GitHub、PyPI、Hugging Face と、計測中の英語版 Wikipedia、Crossref、Europe PMC への接続を確保する。
3. リポジトリのルートで次を実行する。引数は手元の ZIP のパスに合わせる。

```bash
ZIP="$HOME/Downloads/nano-dora_MMLU-Pro_CORE_LIVE.zip"
python3.12 benchmarks/mmlu-pro/resume_core.py "$ZIP" --check-only
python3.12 benchmarks/mmlu-pro/resume_core.py "$ZIP"
```

ZIP には実行コードが含まれる。信頼できる元の保存物を使うこと。内部の `SHA256SUMS` と
[固定値](checkpoint.json)で内容と件数を照合する。ZIP 全体の発行者署名はない。
検査だけならコードの展開・実行も外部通信も発生しない。

初回は `~/nano-dora-runs/mmlu-pro-core` に展開し、同梱の `core_live/bootstrap.sh` で
固定したソースと入力データを準備する。保存先を変更する場合は、リポジトリ外の未使用パスを
`--work-dir` に指定し、以後も同じパスを使う。中断時は **元の ZIP と同じコマンドで再開**する。
既存の作業ディレクトリを再展開せず、追加分を保持する。

## 継続条件と完了判定

- 同梱の `core_live/continue.sh` を使い、保存された `core_live/run/slots` と負荷ガードに応じてtask投入数を調整する。64は添付ZIPのschedulerが扱うslot上限で、固定の実並列数や各runnerの能力を示さない。負荷制御と通信のバックオフを維持する。GPQA用科学モジュールは無効のまま。コアによる外部参照と計算は有効。判断前に正答を参照しない。
- 実行中は約 30 分ごと、終了時と通常の割り込み時にも `core_live/checkpoint.py` を呼ぶ。新しい ZIP は作業ディレクトリ直下に作る。元の ZIP と同名なので、保存先を分けて保持する。
- 完了時には新しい ZIP の `progress.json` で `state=COMPLETE`、保存・採点とも 12,032、失敗 0、`results/verification.json` で独立照合の `outcome=matched` を確認する。途中停止や未照合を完走として報告しない。
- 全問基準の正答率、回答率、回答した設問の正答率を区別する。ランダム選択の期待正解数は各設問の選択肢数を k として 1/k を合計し、全問と実際に回答した集合を分けて `results/random_baselines.json` で確認する。
- 問題文、選択肢、正答キー、取得した外部資料の本文はリポジトリに追加しない。入力・実行コードの版、固定順、引継ぎ時の集計は [checkpoint.json](checkpoint.json) に記録してある。

## GitHub Actions の実行記録

この計測で実行する全runの完全なActions log、集計report、run ID・commit・hash・照合結果を [実行証拠の保存規則](../../docs/GITHUB_ACTIONS_EVIDENCE.md) に従ってリポジトリへ保存する。
