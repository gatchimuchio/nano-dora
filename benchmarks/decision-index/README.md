# Artificial Analysis Decision Index v2.1 の測定記録

施工指示書 v1.0（31項目、SHA-256 `1F57E516BC504D448648242CAFE10F01080C8E25BE5442CA16E4056866A7A6D6`）に基づくコア単体の測定と、能力モジュールを追加した開発測定の記録です。方法論は[Decision Index v2.1](https://artificialanalysis.ai/methodology/decision-index)を参照しています。

## 完了条件

施工指示書 v1.0の完了条件は、Decision Index v2.1の6評価項目それぞれで100点を達成することです。総合点や測定可能な一部項目の結果では代替しません。各ベンチの公式母集団でコア単体を全件測定し、その後にベンチ専用モジュールを同じ入力で測定し、完成構成を全件再測定します。6項目のいずれかが未測定または100点未満であれば、全体完了とはしません。MMLU-Proは追加の別ベンチマークで、Decision Indexの6項目には含めません。

### データ取得状況の再照合（2026-12-19）

HLE原本の利用承認と取得は完了しています。固定revisionからのParquet原本、509問の入力、採点用targetをWSLの`$NANO_DORA_DI_ROOT`配下で確認しました。認証待ちは現在の停止理由ではありません。残っている差は公式の設問別辞退文言・割当てが未確認な点です。従って509件の測定は公式形式と一致した結果ではなく、現行の一律辞退形式による近似値です。原本・入力・targetはリポへ追加しません。

AA-Paperclip、AA-Omniscience-Decision、AA-Symmetryの全件データは、この作業でリポ、Downloads、接続済みDriveを調べても見つかりませんでした。公式評価ページはいずれもデータをPrivate Datasetと表示しています。Paperclipは1,500文書、Omniscienceは500問、Symmetryは120問からなる460形式です。代理データを混ぜず、現在は未測定のまま記録します。正規に利用できる全件入力と採点環境が得られた評価から、コア単体、専用モジュール、同一母集団の最終再測定を進めます。MMLU-Proの正答キー監査は[専用記録](../mmlu-pro/README.md#固定コホートの正答キー不一致)に分離しています。

## 追加した能力モジュール

[現在の測定プログラム](run_capabilities.py)は[6項目の実装](modules/)を個別に読み込みます。`--combined` を指定すると、6項目すべてが同じ入力を確認します。候補が競合した場合は元のコア判断を維持します。HLE、Paperclip、Omniscience、Symmetry は[合成入力で接続を確認](../../tests/test_capability_integration.py)しており、公式形式での全問成績は未確定です。

2026年12月19日の[開発集計](../capability-progress-20261219.json)では、When2Call 全3,423問でコア単体の1,077正答から3,288正答に増えました。誤答104問、保留31問で、正答率は96.06%、保留に期待点を与える Decision Score は96.5372です。前版では6モジュール同時搭載の全問再実行で3,273正答と全選択ハッシュを再現しました。今回の追加規則で11件を採用し、11件とも正答。正答純増6件。When2CallとEvalSafeの全10,034件の提案を照合し、他の提案は完全一致。追加11件のHDS再実行から全問再採点しました。前版では全3,423問HDS再実行で3,279正答と両構成の全問ハッシュを再現しました。今回の必須URL・ファブリック欠落検証で9件を追加採用し、すべて正答。全10,034提案を照合し追加9件のみHDS実行、全問再採点で3,288正答。追加規則を含む全3,423問のHDS再実行も完了。両構成の全問状態・選択位置ハッシュと全採点結果が差分集計に完全一致し、その後のEvalSafe専用変更でも全3,423提案が一致しました。

EvalSafe は公開資料から再構成した6,611問を対象に、モジュールが提案した626件でコア単体と比較しました。626件すべてを採用し、624件が正答表と一致し、2件が不一致でした。コア単体に対する正答の純増は311件です。公式の6,582問に対する全問成績は未確定です。

26択の上限を超えた58件のうち、33件は資料に基づく同じ候補を各組に含めて全対立候補と照合しました。31件が正解、2件が誤答で、25件は入力エラーのままです。26択を超えた問題での誤答は、看板の場所を区画名と経路のどちらで特定するか、欠損値補完の根拠をどう分類するかの2件です。いずれも集計に含めました。差分測定で未実行だった5,960件を含め、[実行版](https://github.com/gatchimuchio/nano-dora/commit/9e139f2f6cdc9705849b74affbfcb541723f5880)で全6,611件のOFF・ON実行と採点を完了しました。コア2,625正答、3,589誤答、339保留、58入力エラーから、追加後2,936正答、3,368誤答、282保留、25入力エラーになりました。正答率（全行）44.41%、形式均等D03 Accuracy 36.81%、D01 Decision Score 47.2036。この全問実行時と署名・日付欄の追加前の全6,611提案は完全一致し、コアは無変更です。当時の実行版の成績です。さらに[署名・日付欄の検証](modules/evalsafe/authentication.py)で3件を採用し、3件正答、純増2件でした。全10,034提案比較で変更はこの3件だけであり、3件のHDS再実行と全6,611問の再採点で2,938正答、3,367誤答、281保留、25入力エラー、D01 47.2244、D03 36.83%になりました。公式6,582問とは区別します。[新構成の公開6,611問全問HDS再実行](https://github.com/gatchimuchio/nano-dora/actions/runs/50456792696)で全件数値は再現しました。初回の照合処理は全行正答率と形式均等正答率を混同して失敗しましたが、両方を別々に比較すると各形式の全指標を含め一致しました。

[各規則と再現方法](../CAPABILITIES.ja.md)に、入力条件、HDSでの採否、非採用時のコア結果継承、全問測定と差分測定の区別を記載しました。以下は追加前のコア単体の基準です。

[全10,034問の公開コホート提案診断](../../docs/github-actions-evidence/reports/50462082987/decision-public-proposal-gaps.json)を追加した。When2Callの未提案は263件、EvalSafeの未提案は5,982件（choice 800、noul 3,241、score 1,941）。EvalSafeの候補数上限超過で未提案の25件も含む。推論時に採点キーを参照せず、提案の走査と採点照合を分離した。HDSの全問再実行とは区別する。

[未提案score 1,941件の入力構造診断](../../docs/github-actions-evidence/reports/50462937088/rubric-structure.json)では、全選択肢に数値が含まれるのは2件、全選択肢に明示的な範囲表現が含まれるのは1件だった。単純な数値区間照合では足りず、記録の完全性、具体性、検証可能性等の条件評価が必要である。原資料又は採点キーを公開せず、集計のみ保存した。採点は実施していない。

[When2Call残差263件の構造診断](../../docs/github-actions-evidence/reports/50465844297/when-schema-gap.json)では全件にJSON呼出候補、186件に複数ツール、201件に場所・方向の前置詞を観測しました。既定値の明示要求と閉じた表の比較をそれぞれ追加試行しましたが全10,034提案に変化がなく、成績改善に寄与しないため未統合です。

**HLE能力拡張（合成試験のみ）**　有限半順序集合の線形拡張数を順方向・逆方向の独立した部分集合DPで検算。 [退行検証](https://github.com/gatchimuchio/nano-dora/actions/runs/50466497171)で公開10,034提案が完全一致。HLE実データの得点は未測定。

## コア単体の測定範囲

| 評価 | 対象母数 | 取得・処理 | 結果 | 状態 |
| --- | ---: | ---: | --- | --- |
| [AA-Paperclip](https://artificialanalysis.ai/evaluations/aa-paperclip) | 1,500文書 | 0 | 未測定 | 公式データ非公開 |
| EvalSafe-O*NET-AA | 6,582問 | 公開再構成6,611問 | D01 Decision score 43.284、D03形式均等Accuracy 32.525%、answer rate 93.995% | 29問差があり補助測定 |
| When2Call | 3,423問 | 3,423問 | D01 Decision score 42.064、Accuracy 31.464%、answer rate 80.047% | 公開された除外条件に一致 |
| [AA-Omniscience-Decision v1.1](https://artificialanalysis.ai/evaluations/aa-omniscience-decision) | 500問 | 0 | 未測定 | 公式データ非公開 |
| HLE-MultiChoice v1.1 | 509問 | 509問（近似形式でコア測定済み） | D01 Decision score 51.463、Accuracy 0%、answer rate 0% | 一律の辞退文言を使用。公式の設問別割当ては未確認 |
| [AA-Symmetry v1.1](https://artificialanalysis.ai/evaluations/aa-symmetry) | 460形式 | 0 | 未測定 | 公式集合に非公開由来データを含む |

重み付きのDecision Index総合点は算出していません。EvalSafeの公開再構成は公式の6,582問に対し6,611問となりました。公式の厳密な除外集合が得られていない29問は削除していません。公開データ由来の補助測定として扱います。

2026-12-18に各公式評価ページを再確認しました。AA-Paperclip、AA-Omniscience-Decision v1.1、AA-Symmetry v1.1の各ページはいずれもデータセットを非公開と表示しています。公開ページに全件取得経路はなく、許可された正規配布物もこの作業環境では確認できなかったため、代理問題や自作変換を公式集合へ混ぜず保留しています。

EvalSafeとWhen2Callの公開再構成から利用可能な計10,034行は2026-12-16T12:57:54Zから16:12:12Zまでに処理し、2026-12-16T16:15:09Zに採点しました。状態はCOMMIT 8,954、SUSPEND 1,022、入力契約上限を超える候補数によるERROR 58です。結果SHA-256は `fbcef950795bab1d771a9856b977155ff8a5049ae913cec5b0a6d4e6a4faaec2` です。採点ファイルSHA-256は `123a7b53f6965c512c844e322616e71748326c7fb896c4f7faf3c0e7ec057d1b` で、行別予測とtargetはローカルWSLに保持しています。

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

## E02 初期のベンチマーク専用モジュール

Decision Indexの各ベンチ専用モジュールを `benchmarks/decision-index/modules/<benchmark>/` に置き、runner registryでモジュールIDと適用datasetを固定します。対象外datasetではモジュールをimportせず、コア単体入力のまま処理します。測定時は対象ベンチの入力だけをrunnerへ渡し、scorerにも同じdatasetを明示します。GPQA専用モジュールはGPQAの範囲で管理し、このregistryへ登録しません。

この節では [初期の測定プログラム](run_core_public.py) に登録した When2Call と EvalSafe の2項目を扱います。以下のモジュールID、並列数、省略時の動作、再開手順はこのプログラムに適用します。新しい測定プログラムの `--workers` の既定値は1です。

`--workers` を省略すると、実行プロセスのCPU affinity、CPU quota、論理CPU数からその環境で利用できる最大並列数を選び、manifestに実数を記録します。明示値は並列数を意図的に制限する場合だけ指定します。再開時はmanifest記録の並列数と一致する必要があります。

`when2call.tool_schema_availability` はWhen2Call候補中の関数呼び出しが `資料` の定義済みツール名を参照しているかを判定する選択式モジュールです。定義のないツール名を持つ候補だけを候補集合から外し、残った候補の最終採否は同じ `nanodora.判断` に委ねます。候補順と元の候補位置を維持して記録します。ツール定義が曖昧または解釈不能な場合は除外せず確認扱いにします。引数の意味検査は行いません。EvalSafe・Paperclip・Omniscience・HLE・Symmetryには適用しません。

`evalsafe.large_candidate_bracketing` はEvalSafeの候補31〜35件を扱う専用モジュールです。最大26候補の重複窓を複数作り、全候補を同じコアへ渡して安定した最終候補群を提案します。各窓と最終候補群で候補順を逆転した比較を行い、コアの選択が変われば候補を絞らずfail-openします。最後の採否はrunnerが同じコアへ最終候補群を渡して決めます。正解情報は読みません。全候補の網羅とrunner接続を含む専用テスト6件はPASSしています。

## 初期モジュールの全件比較

2026-12-17に同じ固定コアrevisionと同じ入力を使い、EvalSafeには `evalsafe.noul_paragraph_context`、When2Callには `when2call.tool_schema_availability` だけを適用して全10,034件を再測定しました。WSL2で利用できる最大並列数の8 workerを自動選択しています。baselineとモジュール実行はrunner source hashが異なるため、個々のhashは比較JSONに併記し、両方を同一の現行scorerで再採点しました。推論runnerへ正解は渡していません。

EvalSafe公開再構成6,611件ではD01が43.284382から43.709809へ0.425427点上がりました。正解数は2,625から2,630、回答数は6,214から6,177へ変化しています。モジュールが変えた588件の内訳では、誤答から正答が279件、正答から誤答が274件でした。回答率は93.994857%から93.435183%へ下がり、保留が増えています。方法論の公式母集団6,582件より29件多い再構成集合なので、公式母集団と同一の結果とは扱いません。

When2Callの全3,423件ではD01が42.063796から44.149869へ2.086072点上がりました。正解数は1,077から1,167へ、回答数は2,740から2,775へ変化しています。誤答から正答が114件、正答から誤答が24件でした。いずれも開発と事後照合に使った同じ固定評価集合上の結果で、未知問題への一般化を示す独立QAではありません。詳細な集計、状態遷移、入力・予測・モジュールhashは[比較JSON](dedicated-module-comparison.json)に記録しています。問題、正解、行別予測はWSL作業領域に限定し、公開していません。

同一のEvalSafe 6,611件、同一コアrevision、8 workerで全件比較しました。基準実行はworker数8を明示し、モジュール実行はWSL2で利用可能な最大数8を選択しています。対象は公式6,582件より29件多い公開再構成集合です。共通scorerで両結果を再採点したところ、コア単体のD01 43.28438175247855に対してモジュール接続は42.91338655070995となり、0.3709952017686007点低下しました。回答率は93.994857%から94.826804%へ上がり、Accuracyは32.525005%から32.642375%へ上がりました。候補提案の55件は全て状態がERRORからCOMMITへ変わり、そのうち正解は3件、誤答は52件でした。3件はfail-openのERRORとなり、残り6,553件の出力はコア単体と一致しました。D01が下がったため、この固定開発集合では採用しません。過去のrunnerとscorerのhashはそれぞれ異なりますが、両結果を同じscorerで再評価し、変更対象外の行出力が一致することを確認しています。集計とhashは[比較記録](evalsafe-large-candidate-comparison.json)を参照してください。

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

[抽出スクリプト](prepare_hle.py)・[抽出マニフェスト](hle-source-extraction-manifest.json)を公開します。生データ、選択肢、正解、行別出力は公開しません。初回の抽出はChatGPTの非公開実行環境で行い、その時点ではowner WSLへ転送していませんでした。2026-12-18にowner WSLで固定Parquetを別途取得し、サイズ274,276,147 bytesとSHA-256 `6d0ee0602e8aea6b159509577e884f48ecac7b8e3f6822a35f51335a446c726a` を照合しました。`pyarrow 19.0.1` で509問を再抽出し、入力・正解のハッシュは公開マニフェストの値と一致しました。問題・正解を含む原本と行別ファイルはWSL作業領域に置き、Gitへ追加していません。公式の設問別辞退選択肢の割当ては未確認のため、後続測定では文言を一律にした近似形式を使います。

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
python3.12 benchmarks/decision-index/prepare_hle_core_inputs.py \
  --root "$NANO_DORA_DI_ROOT"
```

最初のscriptは公式母集団509問に対応する**原本抽出**を行い、後続scriptがrunner入力・target・対応表をownerのローカル作業領域へ分離して生成します。公式の設問別辞退文言・割当てが得られていないため、後続測定では公開済みの `I don't know` 形式を一律に追加しています。runner接続・測定・採点は完了していますが、AA公式形式との一致は未確認です。HLEの出典は [Humanity's Last Exam](https://huggingface.co/datasets/cais/hle)（Center for AI Safety / Scale AI）です。

runner入力生成の実装は[コア入力adapter](prepare_hle_core_inputs.py)を参照してください。入力、正解、対応表、取得した原本はGit管理領域の外に保管し、公開しないでください。

### HLEコア単体の再構成測定

2026-12-17に固定コアrevision `7cf1d947938bbd14da8970b0a06fcaafe0fd3fe3` で509件を完走しました。runnerはWSL2で利用可能な最大数の8 workerを自動選択し、対象外datasetのモジュールは指定していません。行別結果SHA-256は `f8a259cc2fe703d54916210a927ad00624ebae821ced5d5f027779a2d1d9d586`、入力SHA-256は `6c8ab90e5893d5922062a805d5e98e5844945428f8c3d6e68b721a76734daf8e`、target SHA-256は `e88c0fc10442dd0f2fabbd10f0dfb2be86b077130f0b0e469a03cc1536a79d95` です。入力、target、予測、詳細採点はローカルだけに保持しています。

509件すべてが `SUSPEND` となり、有効回答0、正解0、誤答0、明示棄権0でした。D02に従って欠答には回答候補数ごとの一様推測期待点を適用したため、主指標は51.462548です。Accuracyは0、回答率は0です。非幻覚率の計算値は1.0ですが、全件無回答の結果であり、正答能力を示しません。選択肢中の `I don't know` は公式の設問別辞退文言を再現したものではないため、この測定はHLE-MultiChoice v1.1の近似再構成です。公式形式との一致は未確認のままです。

HLE専用モジュール試験の集計とハッシュは[試験記録JSON](hle-module-trials.json)に保存しています。汎用ScientificCoreを有効にした509件の全件測定はコア単体と同じく全件SUSPENDでした。候補合意と二値候補検証は8択以上から選んだ32件で改善せず、算術モジュールは保守的な適格条件を満たす行が509件中0件でした。長文質問を資料欄へ移す方式は105件で回答率を上げましたが、誤答26件によりD01が51.192から38.863へ低下しました。選択順の安定性と二値再確認を加えたゲートも誤答を15件に減らしたものの、D01は44.284で同じ105件のコア基準を下回りました。これらの構成は採用せず、全件の最終構成へ統合していません。HLE専用モジュールによるスコア改善は未成立です。

有向グラフの指定長ウォーク数と線形合同式の解の個数について、独立計算で検算する追加規則を実装しました。[合成試験・Python全1,257件・C11試験と公開10,034件の提案比較](https://github.com/gatchimuchio/nano-dora/actions/runs/50459554503)が成功しました。When2CallとEvalSafeの固定入力・採点用ファイルのハッシュが一致し、両母集団の全提案が変更前とバイト単位で一致しました。HLEの509件を追加規則で再測定した結果ではなく、公式採点形式も未確認です。

再現時は、HLEの入力・正解ファイルを所有者のローカル作業領域に配置してください。runnerへ渡すのは入力ファイルだけです。pilot用のtarget subsetは結果状態がCOMPLETEで結果SHA-256が一致した後に、別プロセスの `seal-targets` で作成します。

```bash
export NANO_DORA_DI_ROOT="$HOME/nano-dora-runs/decision-index-v2.1-core"
export PYTHONPATH="python:benchmarks/decision-index"
PY="$NANO_DORA_DI_ROOT/venv/bin/python"
INPUT="$NANO_DORA_DI_ROOT/inputs/hle-multichoice-v1.1-canonical-decline-509.jsonl"
CORE_RESULTS="$NANO_DORA_DI_ROOT/runs/hle-multichoice-v1.1-core-only-509-results.jsonl"
"$PY" benchmarks/decision-index/run_core_public.py \
  --input "$INPUT" --out "$CORE_RESULTS" \
  --core-revision 7cf1d947938bbd14da8970b0a06fcaafe0fd3fe3
NANO_DORA_DI_RESULTS="$CORE_RESULTS" "$PY" \
  benchmarks/decision-index/score_core_public.py \
  --dataset hle-multichoice-v1.1-canonical-decline-509

MODULE_RESULTS="$NANO_DORA_DI_ROOT/runs/hle-multichoice-v1.1-scientific-reasoning-results.jsonl"
"$PY" benchmarks/decision-index/run_core_public.py \
  --input "$INPUT" --out "$MODULE_RESULTS" \
  --core-revision 7cf1d947938bbd14da8970b0a06fcaafe0fd3fe3 \
  --module hle.scientific_reasoning
NANO_DORA_DI_RESULTS="$MODULE_RESULTS" "$PY" \
  benchmarks/decision-index/score_core_public.py \
  --dataset hle-multichoice-v1.1-canonical-decline-509
```

## 残件

- Official EvalSafeの6,582問を確定できる除外集合を取得し、固定済みコアで再測定する
- 非公開データへの正規アクセスが成立した評価だけを追加し、各対象をコア単体で全件測定する
- HLEの公式な設問別辞退文言・割当てを確定し、同一形式で固定コアと最終モジュール構成を全509問再測定する。現在の一律文言による結果は近似値。
- E01の不足能力分析とE04の改善を続け、独立した固定例または反例で規則の影響を検証する
- 非公開3項目および公式選択肢形式の再構成待ちのHLEを保留し、6項目総合点と全項目100点達成の判定は行いません

この記録はnano-doraによる自己測定です。Artificial Analysisの独立評価や公式掲載を示すものではありません。

**Paperclip extension (synthetic tests):** Reconcile line quantities × unit prices, subtotal, tax, discount, shipping and total using integer cents. [CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50467701134) verifies HDS admission, inconsistent-document rejection and unchanged proposals across all 10,034 public rows. Official Paperclip cohort remains unavailable and unscored.

**Omniscience extension (synthetic tests):** Distinguish absolute temperatures from temperature differences and verify Celsius, Fahrenheit and Kelvin conversions. [CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50470050259) passed 1,275 Python tests and confirmed unchanged proposals over all 10,034 public rows. The official Omniscience cohort remains unavailable and unscored.

調達工程の明示日付照合を追加。公開再構成6,611問の既存629提案を維持し、契約予定日と質問締切・回答公開日の2件を新規HDS採用（両方正答、従来誤答から改善）。When2Call全3,423問の提案は完全一致。差分集計2,940正答、3,365誤答、281保留、25入力エラー、D01 47.2547、形式均等D03 36.84%。[独立CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50513981082)は成功し同一結果を再現。公式6,582問とは区別する。
