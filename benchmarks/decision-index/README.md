# Artificial Analysis Decision Index v2.1 コア単体基準

施工指示書 v1.0（31項目、SHA-256 `1F57E516BC504D448648242CAFE10F01080C8E25BE5442CA16E4056866A7A6D6`）に基づくコア単体の部分基準記録です。方法論は[Decision Index v2.1](https://artificialanalysis.ai/methodology/decision-index)を参照しています。

## 現在の成立範囲

| 評価 | 対象母数 | 取得・処理 | 結果 | 状態 |
| --- | ---: | ---: | --- | --- |
| AA-Paperclip | 1,500文書 | 0 | 未測定 | 公式データ非公開 |
| EvalSafe-O*NET-AA | 6,582問 | 公開再構成6,611問 | D01 Decision score 43.284、D03形式均等Accuracy 32.525%、answer rate 93.995% | 29問差があり補助測定 |
| When2Call | 3,423問 | 3,423問 | D01 Decision score 42.064、Accuracy 31.464%、answer rate 80.047% | 公開された除外条件に一致 |
| AA-Omniscience-Decision v1.1 | 500問 | 0 | 未測定 | 公式データ非公開 |
| HLE-MultiChoice v1.1 | 509問 | 509問（原本抽出済み） | 未測定 | owner承認確認済み・公式選択肢形式の再構成待ち |
| AA-Symmetry v1.1 | 460形式 | 0 | 未測定 | 公式集合に非公開由来データを含む |

重み付きのDecision Index総合点は算出していません。EvalSafeの公開再構成は公式の6,582問に対し6,611問となりました。公式の厳密な除外集合が得られていない29問は削除していません。公開データ由来の補助測定として扱います。

コア単体の利用可能な全10,034行は2026-12-16T12:57:54Zから16:12:12Zまでに処理し、2026-12-16T16:15:09Zに採点しました。状態はCOMMIT 8,954、SUSPEND 1,022、入力契約上限を超える候補数によるERROR 58です。結果SHA-256は `fbcef950795bab1d771a9856b977155ff8a5049ae913cec5b0a6d4e6a4faaec2` です。採点ファイルSHA-256は `123a7b53f6965c512c844e322616e71748326c7fb896c4f7faf3c0e7ec057d1b` で、行別予測とtargetはローカルWSLに保持しています。

D01では確率を返さない有効回答を採点時のみ `p=1` とし、モデルが確率を返したとは記録しません。D02に従い通常単問の未回答とERRORは候補数に基づく一様推測の期待点を付けました。EvalSafeのD03 Accuracyはchoice、noul、scoreの3形式を等重みで平均しています。When2Callは単一形式なので全行を平均しています。D05の一様単一選択と一様確率分布の基準点は集計JSONに分けて記録しています。

初回の10,034件試行は無効です。EvalSafe文書と設問を一つの問い文へ連結し、When2Callのツール定義も問い文へ連結していました。APIの資料欄に与えるべき文脈が欠けていたため、旧出力はローカルの `runs/invalid-input-mapping/` に分離して保全し、現在の基準結果に含めていません。

再計測ではEvalSafeの全文書を `資料`、個々の設問を `問い` として分け、When2Callでは会話を `問い`、各ツール定義を個別の `資料` として与えます。候補と候補順を維持し、targetは採点完了まで分離します。公開API上限を超える32〜35候補の行は切り詰めず入力不正として記録します。

## 実行条件と記録

- 対象APIは `nanodora.判断(要求, 科学モジュール=False)`
- 正しい文書・ツール定義マッピングの基準revisionは `7cf1d947938bbd14da8970b0a06fcaafe0fd3fe3`
- 実行環境はWSL Ubuntu 24.04、x86_64、AMD Ryzen 5 3500U、8論理CPU、Python 3.12.16
- packageは `nano-dora 0.2.0b12`、`minidora-notnn 0.6.0b1`（revision `fe5822de63644bdaea9208a98046f71684dffae2`）、`pyarrow 19.0.1`
- worker数は8、順序は固定入力JSONLの行順を維持し、完了順に追記
- 推論runnerは問い・候補・資料だけを読み、採点用targetは全件終了後にscorerが読み込む
- EvalSafeはCOMMIT 6,214、SUSPEND 339、ERROR 58で、When2CallはCOMMIT 2,740、SUSPEND 683でした。コアは確率を返していません。未回答と入力不正は施工指示書の採点方法に従い一様推測期待値で処理しています
- 有効な再計測の進捗と完了後の指標は[集計JSON](core-public-baseline.json)へ記録します
- 詳細な行別予測と採点データはローカルWSLの `$HOME/nano-dora-runs/decision-index-v2.1-core/` に保持し、リポジトリには問題文、選択肢、正解、非公開資料を格納していません

公開ソースは `typesafeAI/evalsafe-onet` revision `bda14bdd85be4d93140a842332359f526543b314`（Apache-2.0）と `nvidia/When2Call` revision `0582f7749df63a96fdc3070932e83e72396ace53`（CC BY 4.0）です。When2Callは公式方法論の229 task IDを行単位で照合して除外し、同じsource IDを持つ別カテゴリの行は保持しています。配列シャッフルseedは `20261216` です。

再実行時は、上記revisionのソースを作業用ディレクトリへ取得し、固定したnano-dora core revisionを使って次を実行します。元データとtargetは作業用ディレクトリに置き、Gitへ追加しません。

```bash
export NANO_DORA_DI_ROOT="$HOME/nano-dora-runs/decision-index-v2.1-core"
mkdir -p "$NANO_DORA_DI_ROOT/source"
git clone https://github.com/typesafeAI/evalsafe-onet.git "$NANO_DORA_DI_ROOT/source/evalsafe-onet"
git -C "$NANO_DORA_DI_ROOT/source/evalsafe-onet" checkout --detach bda14bdd85be4d93140a842332359f526543b314
git clone https://github.com/nvidia/When2Call.git "$NANO_DORA_DI_ROOT/source/when2call"
git -C "$NANO_DORA_DI_ROOT/source/when2call" checkout --detach 0582f7749df63a96fdc3070932e83e72396ace53
git clone https://github.com/gatchimuchio/nano-dora.git "$NANO_DORA_DI_ROOT/source/nano-dora"
git -C "$NANO_DORA_DI_ROOT/source/nano-dora" checkout --detach 7cf1d947938bbd14da8970b0a06fcaafe0fd3fe3
python3.12 -m venv "$NANO_DORA_DI_ROOT/venv"
"$NANO_DORA_DI_ROOT/venv/bin/python" -m pip install "$NANO_DORA_DI_ROOT/source/nano-dora" pyarrow==19.0.1
"$NANO_DORA_DI_ROOT/venv/bin/python" benchmarks/decision-index/prepare_public.py
"$NANO_DORA_DI_ROOT/venv/bin/python" benchmarks/decision-index/run_core_public.py \
  --input "$NANO_DORA_DI_ROOT/inputs/evalsafe-public-agreement-6611.jsonl" \
  --input "$NANO_DORA_DI_ROOT/inputs/when2call-filtered-3423.jsonl" \
  --out "$NANO_DORA_DI_ROOT/runs/core-public-results-corrected.jsonl" \
  --core-revision 7cf1d947938bbd14da8970b0a06fcaafe0fd3fe3
export NANO_DORA_DI_RESULTS="$NANO_DORA_DI_ROOT/runs/core-public-results-corrected.jsonl"
"$NANO_DORA_DI_ROOT/venv/bin/python" benchmarks/decision-index/score_core_public.py
```

`prepare_public.py` は評価ソースを固定revisionで作業用ディレクトリに用意する工程を含みません。固定revisionのソースファイルを先に配置してください。HLEはowner本人の利用条件受諾とアクセス承認を確認し、別工程で原本から509問を抽出しました（下記）。過去の集計JSONは当時の状態を保持します。

## E01 コア単体の初期原因分析

行別の入力・予測・targetはローカルだけで照合し、集計した診断を[診断JSON](e01-core-diagnostics.json)に記録しています。EvalSafeでは候補31〜35件の58問が、公開APIの最大26件制限により入力エラーになりました。候補は切り詰めていません。When2Callでは683問が保留となり、そのうち667問は参照由来の差を作れず、16問はHDSのK質問射影が質問関係を保持できず選択前に停止しました。参照文脈の未解決など残差数は重複を含みます。

When2Callの全3423行ではCOMMIT 2740問のうち1077問が正解、1663問が誤答でした。ツール定義を含まない258問はすべて保留し、targetを用いた事後診断では全258問が `cannot_answer` カテゴリでした。この観測を受け、E02で定義のないツール名だけを除外する選択式モジュールを試作しました。HDSの意味損失16問も誤答に変換せず、現在は保留として記録しています。16件の再現実行では、12件がThai・Devanagari・Hangul文字を含み、4件がLatin文字を含む入力でした。すべて同じ固定MINIDORA revisionで `HDS_K_QUESTION_意味_LOSS` となりました。Latinの長文は質問文ではなく画像説明JSONで、問いとしての意図が入力に含まれるかも未確定です。文字種は観測値で、原因仮説の検証は続いています。

これはE01の途中経過です。ツール可用性の規則はE02で全件測定しました。API上限の拡張と英語質問の意味射影について原因と安全な改善範囲を引き続き検証します。確率はコアから返らないため、確信度校正は未測定です。

## E02 ベンチマーク専用モジュール

Decision Indexの各ベンチ専用モジュールを `benchmarks/decision-index/modules/<benchmark>/` に置き、runner registryでモジュールIDと適用datasetを固定します。対象外datasetではモジュールをimportせず、コア単体入力のまま処理します。測定時は対象ベンチの入力だけをrunnerへ渡し、scorerにも同じdatasetを明示します。GPQA専用モジュールはGPQAの範囲で管理し、このregistryへ登録しません。

現時点で入力を固定して実測できるEvalSafeとWhen2Callには個別モジュールを実装しています。PaperclipとOmniscienceは公式問題が非公開、HLEは公式選択肢形式の再構成待ち（原本509問抽出済み）、Symmetryは必要な公式形式・非公開由来入力を未取得のため、それぞれの専用モジュールは未実装です。入力を取得した評価ごとに、まず固定コア単体を測り、その評価専用モジュールを作成して同じ入力で比較します。別評価のモジュールを代用しません。

`--workers` を省略すると、実行プロセスのCPU affinity、CPU quota、論理CPU数からその環境で利用できる最大並列数を選び、manifestに実数を記録します。明示値は並列数を意図的に制限する場合だけ指定します。再開時はmanifest記録の並列数と一致する必要があります。

`when2call.tool_schema_availability` はWhen2Call候補中の関数呼び出しが `資料` の定義済みツール名を参照しているかを判定する選択式モジュールです。定義のないツール名を持つ候補だけを候補集合から外し、残った候補の最終採否は同じ `nanodora.判断` に委ねます。候補順と元の候補位置を維持して記録します。ツール定義が曖昧または解釈不能な場合は除外せず確認扱いにします。引数の意味検査は行いません。EvalSafe・Paperclip・Omniscience・HLE・Symmetryには適用しません。

`evalsafe.large_candidate_bracketing` はEvalSafeの候補31〜35件を扱う専用モジュールです。最大26候補の重複窓を複数作り、全候補を同じコアへ渡して安定した最終候補群を提案します。各窓と最終候補群で候補順を逆転した比較を行い、コアの選択が変われば候補を絞らずfail-openします。最後の採否はrunnerが同じコアへ最終候補群を渡して決めます。正解情報は読みません。全候補の網羅とrunner接続を含む専用テスト6件はPASSしています。実データでの接続スコアは未測定です。

入力だけを使ったWhen2Call事前検査では、3423行のうち1295候補が定義済みツール名に一致しませんでした。完了済みbaseline targetとの事後照合では、対象カテゴリはすべて `cannot_answer` で、`tool_call` 正解候補の除外は0件でした。別途試作した引数スキーマ照合では146候補に不一致が出て、そのうち103件はtarget上の正解 `tool_call` 候補でした。この検査は不完全と判断し、候補除外には採用していません。事後照合は候補集合と正解カテゴリを比べるだけで、モジュール実行へtargetは渡しません。

過去の10,034行モジュール比較は、旧ID `tool_schema_availability` が両datasetを通るrunnerで実行されました。EvalSafeの指標と状態は変わらず、効果はWhen2Callに限られます。この結果は当時の固定開発集合の記録として保持し、ベンチ境界を明示する現在のrunnerによる個別比較と区別します。実行結果SHA-256は `29fb22cdba6a1f81d66135cfe1932ba6b75e82c7dbc7927896c24c7ecb8ac579`、採点ファイルSHA-256は `8262e33b215002cadde56b5b961f130a653be93652d18753551e998a3daf2afb` です。入力ハッシュ、runner・module・scorerのハッシュ、集計結果と比較遷移は[当時の比較JSON](tool-schema-availability-comparison.json)に記録しています。

When2CallのD01は42.063796377446685から44.149868536371606へ2.086072158924921点増えました。正解数は1,077から1,167、回答率は80.04674262342975%から81.0692375109553%へ変化しました。状態遷移はSUSPENDからCOMMITが43問、COMMITからSUSPENDが8問です。正誤遷移は誤答から正答が114問、正答から誤答が24問で、正解数の純増は90問でした。EvalSafe公開再構成の指標と状態は変わらず、公式6,582問との母集団差29問も残っています。

これは開発に使った同じ固定評価集合上の比較です。正解情報を使った事後照合も開発時に行っているため、独立検証や未知問題への一般化を示す結果ではありません。正解ラベルは推論runnerへ渡しておらず、スコア差だけで全項目達成や総合点を宣言しません。module flagを指定しない実行がコア単体です。

```bash
"$NANO_DORA_DI_ROOT/venv/bin/python" benchmarks/decision-index/run_core_public.py \
  --input "$NANO_DORA_DI_ROOT/inputs/when2call-filtered-3423.jsonl" \
  --out "$NANO_DORA_DI_ROOT/runs/when2call-tool-schema-results.jsonl" \
  --core-revision 7cf1d947938bbd14da8970b0a06fcaafe0fd3fe3 \
  --module when2call.tool_schema_availability
NANO_DORA_DI_RESULTS="$NANO_DORA_DI_ROOT/runs/when2call-tool-schema-results.jsonl" \
  "$NANO_DORA_DI_ROOT/venv/bin/python" benchmarks/decision-index/score_core_public.py --dataset when2call-filtered-3423

"$NANO_DORA_DI_ROOT/venv/bin/python" benchmarks/decision-index/run_core_public.py \
  --input "$NANO_DORA_DI_ROOT/inputs/evalsafe-public-agreement-6611.jsonl" \
  --out "$NANO_DORA_DI_ROOT/runs/evalsafe-large-candidate-results.jsonl" \
  --core-revision 7cf1d947938bbd14da8970b0a06fcaafe0fd3fe3 \
  --module evalsafe.large_candidate_bracketing
NANO_DORA_DI_RESULTS="$NANO_DORA_DI_ROOT/runs/evalsafe-large-candidate-results.jsonl" \
  "$NANO_DORA_DI_ROOT/venv/bin/python" benchmarks/decision-index/score_core_public.py --dataset evalsafe-public-agreement-6611
```

## HLE-MultiChoice v1.1 原本取得・抽出（2026-12-18）

owner本人のアクセス承認をHugging Face上で確認し、公式 `cais/hle` の固定revision `5a81a4c7271a2a2a312b9a690f0c2fde837e4c29` の原本Parquetを取得しました。原本2,500問から画像なしの選択式513問を選び、Artificial Analysis方法論に明示された4 IDを除外して509問を確定しました。件数、入出力分離、ID一意性、ハッシュの再現性を検証しています。

[抽出スクリプト](prepare_hle.py)・[抽出マニフェスト](hle-source-extraction-manifest.json)を公開します。生データ、選択肢、正解、行別出力は公開しません。初回の抽出はChatGPTの非公開実行環境で行い、その時点ではowner WSLへ転送していませんでした。2026-12-18にowner WSLで固定Parquetを別途取得し、サイズ274,276,147 bytesとSHA-256 `6d0ee0602e8aea6b159509577e884f48ecac7b8e3f6822a35f51335a446c726a` を照合しました。`pyarrow 19.0.1` で509問を再抽出し、入力・正解のハッシュは公開マニフェストの値と一致しました。問題・正解を含む原本と行別ファイルはWSL作業領域に置き、Gitへ追加していません。公式の設問別辞退選択肢の文言は未取得のため、測定は未実施です。

ownerのアクセス権がある環境で固定原本を取得し、同じ抽出を再現できます。データセットの公開再配布は行わないでください。

```bash
export NANO_DORA_DI_ROOT="$HOME/nano-dora-runs/decision-index-v2.1-core"
# Hugging Faceで承認済みのアカウントによる認証が必要
hf download cais/hle data/test-00000-of-00001.parquet \
  --repo-type dataset --revision 5a81a4c7271a2a2a312b9a690f0c2fde837e4c29 \
  --local-dir "$NANO_DORA_DI_ROOT/source/hle-download"
python -m pip install pyarrow==19.0.1
python benchmarks/decision-index/prepare_hle.py \
  --parquet "$NANO_DORA_DI_ROOT/source/hle-download/data/test-00000-of-00001.parquet"
```

これは公式母集団509問に対応する**原本抽出**です。公式の辞退選択肢の設問別文言は未取得のため、付加していません。推論runnerへの接続・測定・採点はまだ行っていません。HLEの出典は [Humanity's Last Exam](https://huggingface.co/datasets/cais/hle)（Center for AI Safety / Scale AI）です。

## 残件

- Official EvalSafeの6,582問を確定できる除外集合を取得し、固定済みコアで再測定する
- 非公開データへの正規アクセスが成立した評価だけを追加し、各対象をコア単体で全件測定する
- HLEの509問を公式選択肢形式に変換し、固定コア単体を測定する。設問ごとの公式辞退選択肢の文言対応は未取得。
- E01の不足能力分析とE04の改善を続け、独立した固定例または反例で規則の影響を検証する
- 非公開3項目および公式選択肢形式の再構成待ちのHLEを保留し、6項目総合点と全項目100点達成の判定は行いません

この記録はnano-doraによる自己測定です。Artificial Analysisの独立評価や公式掲載を示すものではありません。
