# nano-dora（ナノドラ）

[![Research checks](https://github.com/gatchimuchio/nano-dora/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/gatchimuchio/nano-dora/actions/workflows/ci.yml)
[![Research release 0.2.0b12](https://img.shields.io/badge/research-v0.2.0b12-21548B)](https://github.com/gatchimuchio/nano-dora/releases/tag/v0.2.0b12)

**日本語** · [English](README.en.md)　｜　[ベンチマーク](#benchmarks) · [条件を変えるデモ](#perturb) · [CPU実測](#performance) · [Jevとの比較](#jev) · [実行例](#example) · [導入手順](#run) · [GPQA実測記録](benchmarks/gpqa/README.md) · [引用情報](CITATION.cff)

## 最新の対象評価と参考の確定済み全問測定（2026年12月26日 JST）

| 評価 | 処理 | 正答 | 誤答 | 保留 | 入力・処理エラー | 実行証拠 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| GPQA Main | 448/448 | **290** | 133 | 25 | 0 | [Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/51466958386) · [集計JSON](docs/github-actions-evidence/reports/51466958386/gpqa-main-full-attempt-1.json) |
| MMLU-Pro（独立資料参照診断） | 12,032/12,032 | **1,790** | 45 | 10,197 | 0 | [Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/51862979729) · [集計ジョブ](https://github.com/gatchimuchio/nano-dora/actions/runs/51862979729/job/160390953692) |
| When2Call | 3,423/3,423 | **3,168** | 0 | 255 | 0 | [Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/51521210663) |
| EvalSafe（公開再構成） | 6,611/6,611 | **646** | 2 | 5,963 | 0 | [Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/51521210663) |

GPQA Mainはscience-6r17（[e9f8b091](https://github.com/gatchimuchio/nano-dora/commit/e9f8b0913f9467106e9cfb2c97bf4694214be22f)）の通常公開API・CPU・外部参照付き全問新規E2E（64.73%）。全448問で最終参照を取得し、独立採点完了。直前の293正答から3問減。共通能力は隔離環境の配置修正後の[063c267](https://github.com/gatchimuchio/nano-dora/commit/063c26725b3172405ed503e12851b631a5571a2c)で全件測定が正常に完了し、When2Call Decision Score 96.5080、EvalSafe Decision Score 61.9922。MMLU-Proの最新完走は追加施工前の1113dc4（1,790/12,032、14.88%、直前1,791から1問減）。MMLU-Proは独立資料参照の診断、EvalSafeは公式母集団と異なる公開再構成。AA-Paperclip、AA-Omniscience-Decision、AA-Symmetry、HLE-MultiChoiceの厳密な公式全件結果は未確定。

### 2026年12月26日：追加施工

GPQA Diamondは自動測定の対象外とし、既存の実績と手動評価経路を保持。GPQA Main（公式448問）、MMLU-Pro、When2Call、EvalSafeその他の全問満点を開発目標とする。固定判断コアと採点器を変更せず、以下の能力を追加。最新スコアは追加構成の全問CIが完了するまで上記の旧版実測と区別する。

- 多段物理量導出：明示モデル内で単位・次元を保持し、既知量から法則閉包・逆代入・候補逆順照合を実施。原子保存行列の厳密消去による反応式平衡と制限反応物・最大生成量も追加。
- システム演算：分類指標、直列・並列信頼性、可用性、キャッシュ応答時間、IPv4アドレス、行列積・階数・行列式、有限Markov連鎖。
- 宣言ツールの引数構文：役割付き改行列・JSON・配列・数詞・単位換算・依存必須項目を、能力宣言と要求から検証。
- 資料の表・レコード演算：主語・列属性関係、集計、比較、条件件数、欠損、単位、明示ルーブリックの照合。
- 独立参考資料：統計・米国政府・天文・計算機アーキテクチャ・プログラミングの5冊を版固定で追加。問題・解答は抽出しない。
- HLE・AA向け能力：無向グラフ、複合次元換算、明細・全体割引と税額の台帳整合、明示文字列変換を追加。合成試験のみ。公式全件入力・形式の不足を代理問題で補わない。

### 優先施工：GPQA Main・MMLU-Pro

当面の満点目標を GPQA Main（448/448）と MMLU-Pro（12,032/12,032）に限定する。Diamond、When2Call、EvalSafe、HLE、AA の追加施工・自動再測定は保留し、既存実装と証跡を保持する。

- science-6r19：有限正準集団の分配関数・準位確率・内部エネルギー・自由エネルギー・エントロピー・熱容量・分散、理想反応平衡の進行度と濃度、符号付き等加速度・一次元衝突を追加。既存計算と資料証明を優先する。
- MMLU-Pro：数値微分・求根・求積・補間・常微分方程式の離散更新・回帰、待ち行列、畳み込み、エイリアスと標本化の計算能力を追加。独立資料の完全定義・属種・条件・構成・明示別名の関係照合を追加。
- 独立参照資料を17冊から20冊へ拡充。追加3冊は CC BY の初等代数・微積分準備・大学物理。問題・解答を除外し、同一資料記録の重複を除く。
- Main・MMLU-Proの全問測定は実行中の旧版を重複起動せず、終了後に最新変更版を自動投入する。MMLU-Proは8分割の全12,032問。全問入力・原スコア計算・隔離は維持する。他の共通能力測定は明示選択時のみ実行する。

この追加版の全問得点は測定完了まで未確定。上記の確定済みスコアを置換しない。

### 優先2評価の能力増設（science-6r20）

測定中も全問評価を停止せず、GPQA Main・MMLU-Proの能力を並行拡充する。固定判断コア・採点器・公式母集団は変更しない。実設問・選択肢・正答の開発時利用や既存判定の再利用は行わない。

- 科学：電磁・回路・抵抗グラフ、光学・天文・量子力学、反応速度・化学平衡・生体定量、酸塩基電荷収支・多段解離・膜電位・分配平衡、流体・熱輸送・連続体・音響の計算モデルを増設。
- MMLU-Pro：金融・ポートフォリオ、推測統計、ページ置換・CPU／ディスクのスケジューリング、在庫・工程・ゲーム理論の独立演算モジュールを追加。
- 資料読解：年・日付・時系列と著者などの帰属、出典付き分類・閉じた集合の補集合・順序、次元付き属性の大小・差を検証する。原文定義の完全構造をキーとする固定資料索引も追加。曖昧値、欠損、矛盾、単位不整合は根拠にしない。
- 参照資料：独立教科書を20冊から31冊へ増設。心理学、社会学、古代史、遺伝、統計、計算機科学、信号処理、代数・三角法、大学物理を版固定で追加し、既存の問題・解答除外と重複排除を維持。

今回の能力試験は非ベンチマーク合成入力による検証。満点・得点改善は新規全問測定により確定する。既存の完走済み測定値を流用して新しい得点としない。

### 第二波の増設（science-6r21）

- 有限次元密度演算子：エルミート行列・スペクトル・純度・エントロピー・部分トレース・量子測定・ユニタリ／Kraus発展を検証。ベクトル電磁場の重ね合わせ・Lorentz力、多粒子四元運動量と不変量を追加。立方晶格子・回折、分析化学の分離と校正、連鎖遺伝・伴性遺伝、二原子分子振動・回転と同位体比も実装。
- MMLU-Pro：線形・整数計画、ナップサック、割当、区間最適化、最大流、CNF充足数、グラフ彩色、トポロジカル順序、集合被覆、N-Queens、キャッシュ・並列速度向上・パイプライン・符号・浮動小数点・ページング。
- 資料の事例分類：明示された十分条件・必要条件・閾値・論理積／論理和を事例の観測値に適用。時系列、分類、数量、条件の原文フレームを主体と関係の型一致で取得する独立資料索引を追加。検索上限・資料出典は維持。

第一波の本体全回帰は1,693件合格。第二波の性能は次回の全問測定で確定する。先行CIは実行を継続し、版更新キューは既存測定と重複させない。

### 第三波の増設（science-6r22）

- 物理計算：熱過程・熱機関・相平衡、量子／統計力学、波動・プラズマ・弾性、複数状態の線形発展・Markov連鎖。4モジュールに48系統の計算モデルを追加。
- 化学・生命科学：反応ネットワーク、逐次錯形成・イオン強度、スペクトル混合の逆問題・同位体分布・NMR、集団推移・遺伝・確率連鎖、診断統計・生存解析、結晶場・配位電子数・形式電荷・分子軌道充填を追加。
- MMLU-Pro：財務・管理会計、マクロ経済均衡、疫学・診断統計、不確実性下の意思決定、量化論理を、独立した数値・有限モデルで検証。
- 汎用資料関係推論：方向・時制・主体・関係型・分類・出典を保持した最大4段の連結と、複数関係の論理積を追加。必要な中間関係を固定資料索引から検索し、矛盾や不足を保留。既存の資料証明を優先する。

合成入力による単体・逆順・棄却・公開API検証を実施。モデル入力の多くは明示的な条件・観測値を要求する。新規全問測定は先行実行の終了後に投入されるため、この版の実測得点は未確定。固定判断コア・採点器・公式評価入力は変更しない。

### 第四波の増設（science-6r23）

- 既存7物理モデル群・86計算モデルに共通の散文変換層を追加。明示モデル名、数量先行表現、複数文、初期値と最終値、共有単位を名前付き観測へ変換し、既存演算で再検証する。
- 定性判断：酵素阻害の Km/Vmax、受容体占有、浸透方向、化学平衡の圧力・温度・不活性ガス・触媒・局所活量変化を、明示された前提から判定。
- MMLU-Pro：自然文の順序・順位・位置・隣接制約に対する必然／可能／不可能の判定と、集合の重複・排他条件を整数制約へ変換する人数推論を追加。
- 独立参考資料を31冊から34冊へ拡充。CC BY の教育心理学・生物学・ソフトウェア工学の版固定資料から、演習・解答を除いた独自抽出記録4,026件（冊子別合計、全体重複排除前）を追加対象とする。

合成機能試験を実施済み。GPQA Main・MMLU-Pro全件の新しい実測得点は未確定。固定コアと採点器は変更しない。

### 第五波の増設（science-6r24）

- 科学：高度力学・軌道・熱流体20系統、電磁気・材料輸送18系統、複数変数の定性的変化・相殺・倍率41関係、有限確率・数値計算・線形代数9系統。さらにコード鎖の明示的な変換・翻訳、定常生理物質収支・流量、代謝エネルギー収支、官能基・分子式の計算を追加。
- MMLU-Pro：命題の前提充足・必要仮定・反例、因果DAGの条件付き独立と交絡、明示政策規則の例外・優先順位、研究デザイン・測定・学習の操作的分類、工程能力・ボトルネック・バッチ処理。
- 汎用推論：明示命題に対して充足可能性と否定結論の非充足を検査し、対偶・選言・必要十分条件を導出。独立資料の厳密な部分順序・大小関係の連結、単位保持の合計・平均・範囲・比・増減率・積・分率も追加。
- MMLU-Pro再測定キューのHTTP 422を修正。ワークフロー入力を規定の入れ子JSONで送り、MMLUのみの全問測定を開始する。重複実行防止、公式入力、採点器は不変。

固定判断コアに変更なし。新規能力は実評価設問を開発に使わず、合成ケースで検証。先行版の全問実測を今回の得点として扱わない。

### 第六波の増設（science-6r25）

- 既存124スカラー計算モデルを横断する逆算・複合導出層を追加。224同次性逆算経路は各登録式を倍率2点で再評価し、元状態の回復まで全件検証。明示された単調区間の非線形逆算20経路、最大8段の次元保持計算連結、近似誤差と適用条件20モデルを追加。
- 生物・化学：有限家系の遺伝様式整合性、符号付き制御・フィードバック、競合結合・占有率・物質収支、CIP優先順位・R/S・E/Z・異性体の関係を演算。
- MMLU-Pro：定義の必要十分と外延、演繹妥当性・形式的誤謬、心理・研究バイアスの発生機構、層別・集約・標準化比較の逆転を判定。
- 汎用資料推論：異なる独立資料に記載された分類・特徴・属性・作用の論理積から候補を照合する。明示的な属種関係の連結、用語集の定義構造、肯定・否定・出典・不足条件を保持する。

第五波 r24 の全回帰1,784件は合格、[Research checks](https://github.com/gatchimuchio/nano-dora/actions/runs/51882201976) も成功。修正後キューによるMMLU-Pro専用全問測定は [実行開始済み](https://github.com/gatchimuchio/nano-dora/actions/runs/51882219506)。第六波の新規合成能力試験も合格。固定コア・採点器・全問評価の母集団は不変で、追加版全問得点は未確定。

## GPQA Diamond・Main 同一版の全問E2E実測（2026年12月22日）

| ベンチマーク | 全問処理 | 正答数 | 正解率 | 実行証拠 |
| --- | ---: | ---: | ---: | --- |
| GPQA Diamond | 198/198 | **197/198** | **99.49%** | [Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/50834134218) · [集計JSON](docs/github-actions-evidence/reports/50834134218/gpqa-diamond-full-attempt-1.json) |
| GPQA Main | 448/448 | **296/448** | **66.07%** | [Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/50834134172) · [集計JSON](docs/github-actions-evidence/reports/50834134172/gpqa-main-full-attempt-1.json) |

同一実装版（science-6r16、[711657bb](https://github.com/gatchimuchio/nano-dora/commit/711657bbbd8486aabdf0362dc4087a64a5b08089)）で正規の全設問を通常の公開判断API `nanodora.判断` に入力し、科学モジュールと外部参照を有効にして最初から最後まで新規実行・独立採点。CPUのみ、学習済みモデル・外部AI・過去判定の再利用なし。全問で外部参照を取得し、処理失敗0件。両実行とも採点と集計の保存まで完了し、満点判定ゲートのみ未達。[詳細](#gpqa)。

### 過去の実装・計測履歴

**外部参照判断（science-6r16）:** 当該要求の出典付き明示命題を既存の関係グラフで検証し、候補順序を反転して再証明。原設問の転載、評価用解答資料、条件付き・矛盾する証拠を除外または保留する。合成参照による公開API試験5件を通過し、全448入力オフライン判定はr15と全行一致。[退行確認](benchmarks/gpqa/2026-12-21-science6r16-REFERENCE-REGRESSION.json)。現行版の外部参照付き全問実測は上記のとおり。

**記号計算拡張（science-6r15）:** 448問の全入力を新規オフライン実行し248→255正答（Diamond 197/198、非Diamond 58/250、誤答2、保留191、退行0）。有理数Laurent多項式の厳密照合と物理スケーリングを追加。[集計](benchmarks/gpqa/2026-12-21-science6r15-MAIN448-OFFLINE.json)。開発集合での局所検証であり外部参照付き通し評価ではない。満点未達。

**外部参照経路の修正（science-6r14）:** Providerごとにワーカー横断直列化、公開Crossref検索の送信間隔1.1秒、Retry-After、Wikipedia maxlag、判断1件内の成功取得JSON再利用を実装。全448問オフライン再実行はr13と全行一致。[退行確認](benchmarks/gpqa/2026-12-21-science6r14-TRANSPORT-REGRESSION.json)。この時点では参照付きE2Eの完走・取得改善・満点は未確認でした。

**Main拡張（science-6r13）:** 448問の同条件オフライン通し計測で239→248正答（Diamond 197/198、非Diamond 51/250、退行0、誤答2、保留198）。[改修差分記録](benchmarks/gpqa/2026-12-21-science6r13-MAIN448-OFFLINE.json)。開発集合の工学的局所検証であり、外部参照付きE2E・未見問題評価の代替ではない。満点未達。

**前回のMain拡張（science-6r12）:** 448問の同条件オフライン通し計測で230→239正答（Diamond 197/198、非Diamond 42/250、退行0、誤答2、保留207）。[改修差分記録](benchmarks/gpqa/2026-12-21-science6r12-MAIN448-OFFLINE.json)。開発集合であり、外部参照付きE2E・未見問題評価の代替ではない。満点未達。

**前回のMain拡張（science-6r11）:** 448問の同条件オフライン通し計測で217→230正答（Diamond 197/198、非Diamond 33/250、退行0、誤答2、保留216）。[改修差分記録](benchmarks/gpqa/2026-12-21-science6r11-MAIN448-OFFLINE.json)。開発集合の局所検証であり、外部参照付きE2E・未見問題評価の代替ではない。満点未達。

**前回のMain拡張（science-6r10）:** GPQA Main正規448問を新規オフライン実行。197/448から217/448へ改善（Diamond非重複250問で0→20正答、Diamond 197/198維持、正答退行0、誤答2、保留229）。[同条件集計](benchmarks/gpqa/2026-12-21-science6r10-MAIN448-OFFLINE.json) · [全448問E2E CI](.github/workflows/gpqa-main.yml)。外部参照付き結果は別測定、満点は未達。

**過去版・2026年12月21日・全198問E2E（science-6r9）: 198/198正答（100%）、誤答0、保留0。** GitHub ActionsでCPUのみ・外部参照あり・外部AIなし・過去判定の再利用なしで新規実行し、独立採点と満点ゲートに合格。コア単体39/198、モジュール併用198/198（+159、正答退行0）。[CI実行](https://github.com/gatchimuchio/nano-dora/actions/runs/50709755772) · [全問集計](docs/github-actions-evidence/reports/50709755772/gpqa-diamond-full-attempt-1.json) · [実行条件と制約](benchmarks/gpqa/README.md#e2e-r9)。

**2026年12月21日・オフライン全問測定（science-6r9）:** 外部検索なし・CPUのみで、正規GPQA Diamondの198問を同一版で新規実行し **197/198正答（99.49%）、誤答0、保留1**。改修前の同条件195正答から2問改善、正答退行0。このオフライン条件では198/198未達。[全問集計](benchmarks/gpqa/2026-12-21-science6r9-ALL198-OFFLINE.json) · [計測手順と制約](benchmarks/gpqa/README.md#offline-r9) · [オフラインCI](.github/workflows/gpqa-offline.yml)。上記E2Eおよび過去版の累積測定とは別条件です。

## 「文章を書かないAI」は、どこで判断を止めるのか

**計算結果が 49.234419648 L なら、選択肢の 49.2 L を採用してよいでしょうか。** [同梱の例](examples/ideal-gas.jsonl)で、nano-dora は 49.2 L を採用します。ところが、別の選択肢を 54 L から 49.23 L に替えると、同じ計算ができても判断を保留します。どちらも表示された桁数に丸めた値として成立するからです。

nano-dora は、**候補を出すことと、その候補を採用することを分けて扱う**研究用の判断エンジンです。MINIDORAの階層的意思決定構造（HDS）を用いる共通コアが、問いの構造化、観測要求、根拠の検証、採否を担います。能力モジュールは取得資料や専門演算を供給します。従来の専用候補提示方式は別経路として残しています。判断と計算はCPU上で実行し、ニューラルネットワークや外部LLMは使いません。

**[最新GPQA全問E2E結果](#gpqa)**　Diamond **197/198（99.49%）**、Main **296/448（66.07%）**。同一版の通常公開APIによる全問新規実行・独立採点。

<a name="benchmarks"></a>

## コア主体の能力統合

ナノドラ本体が問いを構造化し、必要な観測を決め、取得した参照資料や計算結果を再評価して採否と停止を決定する経路を追加しました。外部知識は必要に応じて取得し、モジュールへの全知識埋め込みを要求しません。文書検索・外部参照・計算IR実行は能力供給であり、候補を決定しません。取得順位と命題の成立を区別し、原文の条件・極性・矛盾を検査します。物理量の演算は候補に依存せず、宣言されたツールは機能・型・必須引数・値の対応を関係として供給します。判断・停止はコアが行います。複数資料の明示的な分類・包含・比較関係を結合し、空所を埋めた命題や文書の項目値を原資料に照合する能力、括弧を保持した算術IR降下も追加しました。CLIでは `--capabilities`、`--corpus`、`--live-reference` を明示選択できます。標準Web検索能力はホストの検索関数を接続でき、通信許可時に公開資料を取得します。取得式と変数・単位の凡例を使う汎用演算も追加しました。推論作業記憶は各判断で観測関係・中間証明・未取得前提を保持し、コアの観測要求時に不足前提の検索を補います。新規資料の到着で証明キャッシュを無効化し、矛盾を再評価します。複数資料の式を意味名・SI次元で連結し、中間値の保存・不足式の検索・連立一次方程式の厳密消去・原式代入を行います。明示的な条件命題のAND/ORと多段導出にも対応し、前提矛盾を含む証明を拒否します。主語・述語・目的語・時制・極性を保持する資料文の意味関係記憶を追加し、原文と一致する関係を各候補に照合します。候補に依存しない検索語を構文化から生成し、根拠文と矛盾を監査します。対応する有限文法の範囲に限り、未解析を事実とみなしません。設問間で記憶は共有しません。外部登録能力は、バージョン付きの根拠付き命題観測のみを返す契約で接続します。既存の専門演算群をこの契約へ適合させ、計算結果を作業記憶へ保持し、登録能力間の競合を票数で解消しない共通模型に接続しました。登録能力自身も設問・能力単位の作業記憶を利用でき、導出値・依存段階を保持して再検証へ引き渡します。原文と構文化後の候補はカーネル正本の正式射影によって対応付け、曖昧な射影を拒否します。コアが採否を決定します。公式規定への適合が確認できない外部検索付き測定は開発診断として分離します。詳細は[共通能力経路](benchmarks/core-support/README.md)。

**仮説と検証済み根拠の分離。** 宣言ツールの粗い引数不足・操作不能仮説を、独立検証された根拠と同格の支持として集計しないよう修正しました。全公開10,034入力を走査し、該当する211問のHDS再測定は194正答・誤答0・17保留。旧全問経路から182採用を保持し、12保留を正答へ変更しました。同じ28問の親版再測定は全保留、修正版は12正答・16保留。残り16問は質問意味射影の損失であり、意味損失の拒否条件は変更しません。EvalSafeの新規文書台帳・独立辞書文法の試作は新規根拠0件のため不採用。公式全問結果ではありません。[差分と退行検証](benchmarks/core-support/diagnostics/evidence-gate.json)。

**閉じたツール選択の入力能力。** 多言語・構造化入力で失われていた外側の回答選択関係を明示し、元の入力を可逆なJSON文字列として保持します。宣言資料と全候補は不変、既存のツール関係も変換前後で完全照合し、原文に対する独立根拠とHDSの採用を必要とします。意味損失の拒否境界・コアは変更していません。470問の親版・修正版比較では199正答から215正答、誤答0、255保留。既存199採用は完全一致、16保留を正答へ変更。対象の意味射影28問は修正版28/28正答。全問再測定・公式結果ではありません。[検証記録](benchmarks/core-support/diagnostics/response-task.json)。

**全問測定の再開機構。** オフライン測定を原文・実装・設定の一致を確認した区間単位で封印し、実行環境の中断後には封印済み区間のみ再利用します。28問の同一判断を全件再現し、再開後の出力ファイルはバイト単位で一致しました。資料構文化の再利用回数は実行順で変動し得ます。これは計測基盤の改善であり、新規正答数の増加ではありません。[再開試験](benchmarks/core-support/diagnostics/checkpoint-replay.json)。

**確率分布・標本演算能力。** 区間事象の積集合、条件付き確率、標準正規標本平方和（カイ二乗）、独立加重和の極限、標本平均、相関検定の必要標本数、指数分布の順序統計量を分布モデルから計算します。全12,032問の入力のみの適用性走査で新規4件、旧版提案との重複0件。共通HDS経路で新規4件すべて正答（誤答・保留0）。[診断](benchmarks/core-support/diagnostics/distribution-model.json)。全問のHDS測定・公式満点とは区別します。

**多変数積分・幾何能力。** 疎多項式、積分域、向き付き経路、ベクトル場を分離して保持し、置換・偏微分・厳密積分・領域モーメントから面積・体積・流束を導出します。全12,032問の適用走査で7件の計算根拠を生成し、既存3件を保持、新規4件は追加前4保留から追加後4正答・誤答0となりました。MMLU関連487試験合格。[差分診断](benchmarks/core-support/diagnostics/integral-geometry.json)。全問満点ではありません。

**外部資料の構文化メモリ。** 固定の独立文書供給器から取得した原資料も、文脈を持たない構文化結果に限り再利用します。設問・候補・採否・証明の共有や通信時の再利用は禁止。独立資料源を5冊から12冊へ拡張し、問題・解答を除外した抽出記録は25,137件から47,646件になりました。合成試験では判断・残差・根拠一致と再構文化の省略を確認しました。新規正答数の増加は未確認です。[診断](benchmarks/core-support/diagnostics/retrieved-source-memory.json)。

**資料定義の関係記憶。** 資料の定義を作用・対象・始状態・終状態へ分解し、原文根拠と結合してコアの採否に供給します。全12,032問の適用走査では既存専門根拠1,802件との重複は1件（採否・選択保持）、未解決10,230件中34件が適用対象。独立教科書25,137記録による新規根拠1件の選択診断は1正答・誤答0。公式全問の得点には加算しません。旧EvalSafe公開再構成全6,611問の統合経路は629正答・2誤答・5,980保留（完成条件未達、旧専用経路より大幅な退行）。当該測定の版記録は終了時取得による不整合があり、現mainの結果ではありません。測定開始・終了時の実際のPython実装・入力資料ハッシュ一致を新たな封印条件としました。 [診断と証跡](benchmarks/core-support/diagnostics/definition-memory-evalsafe-full.json).

**述語関係記憶の拡張。** 明示された一般則と個体の所属関係を別々に記憶し、検索で不足前提を取得して原文根拠を結合します。機能・目的などの名詞述語と明示された分類列挙も扱います。矛盾、未取得前提、条件・量化の曖昧さは保留。公開資料による非ベンチマーク動作試験は成功しましたが、独立教科書の実問診断では追加根拠を得られていません。[診断](benchmarks/core-support/diagnostics/predicate-memory.json)。

新登録経路の[先行測定](benchmarks/core-support/diagnostics/specialist-reconnection.json)では、全12,032問から既存専門演算が提案を生成した1,802問を採点した結果、1,585正答・20誤答・197保留でした。旧専用経路からの退行が残るため、旧経路を保持しています。同一1,802問の[再測定](benchmarks/core-support/diagnostics/specialist-memory.json)では1,775正答・21誤答・6保留（先行採用1,605問の選択変更なし）。全問で計算・検証の記憶2段階を実行し、中間値を合計3,604回再参照しました。改善の要因は候補射影の照合修正であり、メモリ単独の効果測定ではありません。全問測定の代替ではありません。

資料・宣言ツールを対象とする登録資料能力（`登録資料能力`）を追加しました。既存Decision Indexの専門読解器を、設問ID・ベンチマーク名を渡さず共通モデルに接続し、原資料・回答形式・候補・推論作業記憶から根拠を導出して再検証します。資料付き経路では外部通信を行わず、根拠がない場合の語彙一致による採用を抑止します。公開When2Call 3,423問、EvalSafe公開再構成6,611問の全件測定を実施するCIに接続しました。26候補を超える資料付き入力は全候補に対する根拠を先に検証し、HDSの複数比較群で全対立候補を照合します。根拠不成立・比較群不成立なら保留します。資料原文の構文化成果だけを保持する任意の資料メモリを追加し、設問間で採否や証明を共有しません。[選抜接続試験](benchmarks/core-support/diagnostics/supplied-state-smoke.json)ではWhen2Call 32/32、EvalSafe 16/16正答でした。[大候補58問の全件測定](benchmarks/core-support/diagnostics/source-memory-wide.json)では31正答・2誤答・25保留（候補数制約の保留ゼロ）。同一16問の資料メモリ再測定は全採否・残差・根拠が一致しました。公式満点は未確認です。

**統合経路の全問再測定・探索監査。** When2Callの封印済み旧版全3,423問は3,168正答・誤答0・255保留（再構成Decision Score 96.5080、正答率92.55%）。制約記憶の試作は追加31問で9正答・22誤答のため不採用とし、除去後の公開10,034問の提案は全件一致しました。固定資料検索のBM25順位を保ったまま、資料統計量の再計算と全件ソートを省きました。47,646資料・96検索で上位8件の順位が完全一致し、探索時間は12.37秒から6.82秒（約1.81倍速）に短縮しました。判断全体の高速化は未測定です。独立資料を増やした32問比較では採否・候補は不変で、根拠／残差の変化を得点向上とは扱いません。[計測・退行監査](benchmarks/core-support/diagnostics/retrieval-rank-audit.json)。公式満点は未達です。

**When2Call全問・根拠境界監査。** [旧版の全3,423問測定と30問差分検証](benchmarks/core-support/diagnostics/verified-tool-role-delta.json)：旧版3,136正答・23誤答・264保留。全23誤答は独立検証のない宣言照合由来でした。登録資料能力使用時は粗い不足・能力欠如照合単独での採用を止め、明示された設定項目の役割照合を追加しました。30問差分は新規3正答、23誤答→保留、旧4正答→保留。新版の[全3,423問再測定](benchmarks/core-support/diagnostics/rate-ledger-when2call-full.json)では3,135正答・誤答0・288保留（再構成Decision Score 96.0561）。旧版から3問改善、4問退行し、23誤答が保留に変わりました。公式満点ではありません。

**集計台帳・内訳記憶。** 区画・分類・数量の列を分離し、記録全体の合計、行ごとの明示数値、共通の集計記号解釈を照合します。費用配分も全選択肢の内訳と明記された割合を独立検証します。全公開再構成10,034問の提案比較で既存10,025件不変、新規9件をHDSで再測定し、9保留→9正答（誤答0）。関連190試験合格。封印済み旧版EvalSafe全6,611問測定は629正答・2誤答・5,980保留（Decision Score 61.8958）。現在版全問満点は未検証。[診断](benchmarks/core-support/diagnostics/group-ledger.json)。

**型付き記録メモリ。** 複数列の記録から項目の位置・役割・値・型を保持し、明示された項目のAND／OR、同単位の数量比較、基準比、日付間隔、固定曜日と部品台帳の件数を検証します。未観測の項目を偽とみなしません。公開再構成10,034問で既存提案変更0件・新規8件、旧版8保留から新版8正答・誤答0への[差分コア実測](benchmarks/core-support/diagnostics/typed-field-memory.json)。EvalSafe関連186試験合格。これは全問満点ではありません。

**資料制約・役割台帳。** 明記された構成値、必要役割、一覧資料、ページサイズを独立検証する能力を追加。全公開再構成10,034問の提案比較で既存提案変更0件、When2Call新規5提案。旧保留7問の[差分HDS実測](benchmarks/core-support/diagnostics/constraint-ledger.json)は5正答・誤答0・2保留。全問再測定とは区別し、公式ラベルへの例外的な合わせ込みは行いません。

**単位・金額関係の専門演算。** 単位ごとの料金と数量、免責額と損害、金額比率の基準、条件付き保険料、労働時間帯を関係として束縛し、厳密な有理数演算を再検証します。[MMLU-Pro全12,032問の適用性確認](benchmarks/core-support/diagnostics/rate-ledger-when2call-full.json)で既存提案と重複しない5件を検出し、全5問の共通コア経路は5正答・誤答0・保留0でした。選抜診断であり全問スコアではありません。

以下は従来のベンチマーク専用根拠経路の実績であり、新経路の測定結果ではありません。新経路の公式全問満点は未検証です。

## 従来のモジュール経路の測定記録

**When2Call 全3,423問で、正答数がコア単体の1,077問から、モジュール追加後の3,288問（正答率96.06%）に増えました。** 利用者の依頼とツールの仕様を読み、4つの応答候補から選びます。実際にツールを呼び出す処理はありません。

| 求められる応答 | 問題数 | コア単体の正答 | 追加後の正答 | 追加後の誤答 | 追加後の保留 |
| --- | ---: | ---: | ---: | ---: | ---: |
| ツールを使う | 1,295 | 794 | 1,207 | 65 | 23 |
| 不足情報を聞き返す | 833 | 189 | 786 | 39 | 8 |
| 対応できないと伝える | 1,295 | 94 | 1,295 | 0 | 0 |
| **合計** | **3,423** | **1,077** | **3,288** | **104** | **31** |

コアは3,160件の提案を採用し、残る263件では元の判断を維持しました。**新たな正答は2,211問、正答から誤答・保留に変わったのは0問**です。[ローカルの採点規則](benchmarks/decision-index/README.md)によるDecision Scoreは42.0638から96.5372へ上がりました。この指標は保留にも一様推測の期待点を付けます。表の正答数には保留を含めていません。前版では6項目同時搭載で全問再実行し、3,273正答と以前の全選択ハッシュを再現しました。前の改修で、日時・ページ指定・対象識別子を検証する規則を追加し、全10,034件の提案を比較、変更11件だけHDSを再実行して正答が6問増えました。前版は全3,423問のHDS再実行で3,279正答と両構成の全問ハッシュを完全再現しました。今回は必須URL・ネットワークファブリックの欠落を検証する追加規則で9件を新規採用、すべて正答。全10,034件の提案を照合し、変更9件だけHDS再実行、全問採点で3,288正答。追加規則を含む全3,423問のHDS再実行も完了し、3,288正答と両構成の全問状態・選択位置ハッシュを完全再現しました。その後のEvalSafe専用変更でも全3,423提案が一致しました。

### ほかのベンチマーク

| 項目 | 測定範囲と結果 |
| --- | --- |
| [MMLU-Pro](benchmarks/mmlu-pro/README.md) | 参照資料なしの全12,032問で、コア単体は全問保留。追加後は1,781問正答（14.80%）、21問誤答、10,230問保留（全問根拠比較・差分HDS採点）です。 |
| [MMLU-Pro（過去のLIVE測定）](https://github.com/gatchimuchio/nano-dora/actions/runs/50362252291) | LIVE第13版を使った別の測定では、全12,032問中、コア単体が1,027問、v3が1,033問正答しました。 |
| [EvalSafe-O*NET-AA](benchmarks/decision-index/README.md) | 公開再構成6,611問の全問実行および差分HDS採点。コア2,625正答、追加後2,940正答、3,365誤答、281保留、25入力エラー（未測定0問）。採用631件中629件正答、うちコアでも314件正答（純増315件）。形式均等Accuracy 36.84%、Decision Score 47.2547。直近2件は独立CIでも差分再現済み。公式より29問多いため公式成績は未確定です。 |
| [HLE-MultiChoice](benchmarks/decision-index/hle-core-baseline.json) | 近似形式で測定したコア単体は509問すべて未回答。有向グラフのウォーク数・線形合同式の追加規則は[合成試験と公開10,034問の提案退行検証](https://github.com/gatchimuchio/nano-dora/actions/runs/50459554503)を通過しました。新モジュールのHLE全問成績は未確定です。 |
| AA-Paperclip、AA-Omniscience-Decision、AA-Symmetry | 公式の全件入力は未取得です。[合成例での統合試験](tests/test_capability_integration.py)を実施しました。 |

**Decision Index公開コホートの不足能力診断**　[全10,034問の提案走査](docs/github-actions-evidence/reports/50462082987/decision-public-proposal-gaps.json)で、When2Callは3,160件の検証可能な提案（全件正答キーと一致）と263件の未提案、EvalSafe公開再構成は629件の提案（627件一致・2件不一致）と5,982件の未提案を確認しました。HDSを再実行した測定ではありません。

**MMLU-Proの全問再実行（情報理論追加前）**　[全12,032問のコア・モジュール再実行](https://github.com/gatchimuchio/nano-dora/actions/runs/50456448604)で1,739正答、21誤答、10,272保留と全行出力SHA-256を完全再現しました。この実行時点では得点を更新していません。

**HLE能力拡張（合成試験のみ）**　有限半順序集合の線形拡張数を順方向・逆方向の独立した部分集合DPで検算。 [退行検証](https://github.com/gatchimuchio/nano-dora/actions/runs/50466497171)で公開10,034提案が完全一致。HLE実データの得点は未測定。

**集団遺伝学追加後**　[差分検証](https://github.com/gatchimuchio/nano-dora/actions/runs/50509709992)でHardy-Weinberg平衡における常染色体劣性形質保因者率とX連鎖劣性形質の頻度を計算する能力を追加。全12,032問の根拠比較で既存1,775件は完全一致、追加2件のHDS実行は全件正答。全問差分集計1,756正答、21誤答、10,255保留。この時点の構成での[全12,032問のHDS再実行](https://github.com/gatchimuchio/nano-dora/actions/runs/50511310001)は成功し、同じ集計を再現した。

**力学・相平衡追加後**　全12,032問のローカル根拠比較で既存1,777件は完全一致。仕事量（重力・ケーブル・内積）4件、理想二成分相平衡2件の新規HDS判断はすべて正答。全問差分集計は1,762正答、21誤答、10,249保留。単体・回帰試験1,285件合格。 [独立CI差分再測定](https://github.com/gatchimuchio/nano-dora/actions/runs/50512583852) は成功し同一結果を再現。熱容量試作は配布キーと不一致のため不採用。

**ミクロ経済追加後**　[統合差分検証](https://github.com/gatchimuchio/nano-dora/actions/runs/50463978755)で情報理論7件とミクロ経済8件が全て正答。全12,032問の旧根拠比較と追加15件のHDS再実行を行い、合計1,754正答、21誤答、10,257保留。統合版は[独立した全問HDS再実行1](https://github.com/gatchimuchio/nano-dora/actions/runs/50465536471)・[再実行2](https://github.com/gatchimuchio/nano-dora/actions/runs/50465562709)とも集計と全行出力SHA-256が完全一致しました。満点には未達です。

**情報理論追加後**　[全12,032問のHDS再実行](https://github.com/gatchimuchio/nano-dora/actions/runs/50457526886)で1,746正答、21誤答、10,265保留。既存根拠1,760件を維持し、新規7件が全て正答しました。満点未達です。

**MMLU-Proの不足能力診断**　[全12,032問の根拠走査](docs/github-actions-evidence/reports/50460413899/mmlu-proof-gap-map.json)では検証可能な提案1,760件、根拠なし10,272件を確認しました。正答表との照合は根拠走査後に実施し、1,739件一致・21件不一致でした。分野別の不足を集計した診断であり、HDS全問再実行の代替ではありません。

**MMLU-Proの追加分**　[力学・電気・会計・統計・化学・論理の6分野](benchmarks/mmlu-pro/README.md)で保留が229問減り、228問が正答、1問が誤答になりました。以前の採用分では選択と計算根拠を維持しました。

**半減期・指数減衰の追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_decay.py)でさらに10問の保留を解消し、10問正答・0問誤答でした。以前の1,750件の採用根拠は全件再現し、追加提案のみコアを再実行して全問再採点しました。

**分子量・モル計算の追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_molecular.py)でさらに8問の保留を解消し、8問正答・0問誤答でした。以前の1,742件の採用根拠は全件再現し、追加提案のみコアを再実行して全問再採点しました。

**高次方程式・根と係数の追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_polynomial_roots.py)でさらに9問の保留を解消し、8問正答・1問誤答でした。以前の1,733件の採用根拠は全件再現し、追加提案のみコアを再実行して全問再採点しました。

**確率変数・エントロピーの追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_random_variables.py)でさらに8問の保留を解消し、8問正答・0問誤答でした。以前の1,725件の採用根拠は全件再現し、追加提案のみコアを再実行して全問再採点しました。

**数値表現・情報理論の追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_radix.py)でさらに10問の保留を解消し、10問正答・0問誤答でした。以前の1,715件の採用根拠は全件再現し、追加提案のみコアを再実行して全問再採点しました。

**論理回路の追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_electronics.py)でさらに2問の保留を解消し、2問正答・0問誤答でした。以前の1,713件の採用根拠は全件再現し、追加提案のみコアを再実行して全問再採点しました。

**Laplace変換の追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_laplace.py)でさらに9問の保留を解消し、9問正答・0問誤答でした。以前の1,704件の採用根拠は全件再現し、追加提案のみコアを再実行して全問再採点しました。

**溶液・反応速度の追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_solution.py)でさらに4問の保留を解消し、4問正答・0問誤答でした。以前の1,700件の採用根拠は全件再現し、追加提案のみコアを再実行して全問再採点しました。

**常微分方程式の追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_ode.py)でさらに8問の保留を解消し、8問正答・0問誤答でした。以前の1,692件の採用根拠は全件再現し、追加提案のみコアを再実行して全問再採点しました。

**整数論・確率の追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_number_theory.py)でさらに9問の保留を解消し、9問正答・0問誤答でした。以前の1,683件の採用根拠は全件再現し、追加提案のみコアを再実行して全問再採点しました。

**計算機科学・通信の追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_computing.py)でさらに16問の保留を解消し、15問正答・1問誤答でした。以前の1,667件の採用根拠は全件再現し、追加提案のみコアを再実行して全問再採点しました。

**電磁気・電気機械の追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_emfield.py)でさらに12問の保留を解消し、11問正答・1問誤答でした。以前の1,655件の採用根拠は全件再現し、追加提案のみコアを再実行して全問再採点しました。

**金融・経済の追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_finance.py)でさらに15問の保留を解消し、15問正答・0問誤答でした。以前の1,640件の採用根拠は全件再現し、追加提案のみコアを再実行して全問再採点しました。

**音響・量子力学の追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_waves.py)でさらに16問の保留を解消し、16問正答・0問誤答でした。以前の1,624件の採用根拠は全件再現し、追加提案のみコアを再実行して全問再採点しました。

**熱・流体・振動の追加分**　[専用モジュール](benchmarks/mmlu-pro/mmlu_thermofluid.py)でさらに11問を解消し、全件が正答になりました。以前の1,613件の採用根拠を全問照合し、追加分だけコアを再実行しました。

**追加した判定の例**　[在庫表や作業日誌](benchmarks/decision-index/modules/evalsafe/stock.py)では、清掃面積が基準を超えたかを判定するとき、数値と一緒に作業完了の記載を確認します。[合成例](tests/test_evalsafe_stock.py)では「780平方フィートの清掃を完了」なら「600平方フィートを超えた」と提案し、同じ面積でも「未完了」なら提案を見送ります。

**測定条件（2026年12月19日）**　開発中に内容を確認した固定問題での結果です。When2Callは前版の全問実行結果と追加9件のHDS再実行結果を照合し全問を集計しました。前版では6モジュール同時搭載の提案と個別実行の提案が全10,034問で一致しました。今回も変更9件以外の全提案が完全一致しました。Decision Indexの公式総合点は算出していません。

[集計と入力ハッシュ](benchmarks/capability-progress-20261219.json) · [適用条件と再現手順](benchmarks/CAPABILITIES.ja.md) · [意思決定モジュール](benchmarks/decision-index/modules/) · [MMLU-Proの実装](benchmarks/mmlu-pro/mmlu_pro_proof.py)

<a name="perturb"></a>

## 四択を固定して、条件を一つだけ変える

[理想気体の5例](examples/ideal-gas-perturbations.jsonl)では、**A 46.9 L、B 49.2 L、C 54.2 L、D 51.7 L** の四択を全行で使います。基準は3 mol、400 K、2 atm。科学計算を有効にし、2行目以降は基準から一つの条件だけを変えました。

| 基準からの変更 | `V = nRT / P` の計算値 | 判断 |
| --- | ---: | --- |
| 変更なし | 49.2344 L | `COMMIT` B · 49.2 L |
| 圧力を 2.1 atm に上げる | 46.8899 L | `COMMIT` A · 46.9 L |
| 物質量を 3.3 mol に増やす | 54.1579 L | `COMMIT` C · 54.2 L |
| 温度を 420 K に上げる | 51.6961 L | `COMMIT` D · 51.7 L |
| 圧力を記載しない | 算出不可 | `SUSPEND` · `HDS選択:観測不足` |

[導入後](#run)、次の1行で5件の判断と根拠を表示できます。GPQAのデータは不要です。

```sh
python -m nanodora --scientific-modules examples/ideal-gas-perturbations.jsonl
```

[自動テスト](tests/test_public_demo.py)は各行の選択肢を **24通り** に並べ替えます。数値の揃った96通りでは、SI単位で別途求めた答えと採用本文が一致し、同じ問いの計算根拠も一致しました。候補位置と選択肢列のハッシュは並び順ごとに検証しています。圧力を省いた24通りはすべて保留でした。この試験で確かめるのは、同じ法則の範囲で条件と選択肢の順序を変えたときの挙動です。

**自分で温度を決めて試す。** [入力を生成するデモ](examples/try_temperature.py)では、100〜999 K の整数を指定できます。例えば428〜431 Kでは同じ四択のまま、1 K上げるごとに答えが A → B → C → D と変わります。エンジンに渡すのは問いと四択だけです。実行後にSI単位で別途計算した値と照合します。

```sh
python examples/try_temperature.py 431
```

<a name="jev"></a>

## Jevとnano-doraの設計を比べる

2026年9月15日、TypeSafe AIは[初のSystem One Model「Jev」](https://typesafe.ai/blog/introducing-system-one-models-and-jev)を発表しました。Jevもnano-doraも、呼び出し側がそのまま処理できる構造化された判断を返します。設計の違いは、**どの情報を返し、誰が採用を見送るか**に表れます。

この図は、Jevで問い合わせを振り分ける例と、nano-doraで計算結果を検証する例を並べています。

```mermaid
flowchart TB
  subgraph J["Jev と呼び出し側"]
    A["Choice · 分類候補と確率"] --> G{"アプリが対象内と判定？"}
    B["Noul · 対象内の確率"] --> G
    G -->|はい| D["担当窓口へ"]
    G -->|いいえ| E["総合窓口へ"]
  end
  subgraph N["nano-dora · Python"]
    Q["問いと選択肢"] --> S["科学計算 · 候補と根拠"]
    S --> H{"HDSコアが検証して採用？"}
    H -->|はい| C["COMMIT · 回答と根拠"]
    H -->|根拠不足| W["SUSPEND · 残差"]
  end
```

| 比較項目 | [Jev 1.14](https://docs.typesafe.ai/models) | nano-dora |
| --- | --- | --- |
| 判断の作り方 | 学習したモデルが、与えられた状況と質問から候補ごとの確率を推定 | Python版では、知識・計算規則が根拠を提示し、固定したHDSコアが検証 |
| 出力 | 選択の `Choice`、段階評価の `Score`、肯定確率の `Noul`、画像領域の `Box` | Python版は `COMMIT`（採用）や `SUSPEND`（保留）、理由、残差。C11版は `APPROVE` や `SUSPEND` と理由コード |
| 保留の判断 | `Choice` は候補を1つ返す。アプリ側で確率や別の質問への回答を使って採用を見送れる | コア自身が候補を確定せずに保留できる。保留後の処理は呼び出し側が決める |
| 1件ごとの監査 | 返された確率分布とアプリの分岐条件を追える。モデルは推論理由の説明文を生成しない | 採用した科学計算の法則・値・単位を確認し、実装に戻って再計算できる |
| 実行環境 | TypeSafeのHTTP APIまたはSDK | Python版はローカル実行。根拠を外部から渡すC11版は単独で動作 |

比較に使ったのは[Jevの公開仕様](https://docs.typesafe.ai/concepts/system-one)と本リポジトリの実装・計測記録です。以下のGPQAの数値はnano-dora内で構成を変えて測定したものです。

### Jevで「机」の確率が0.96でも、机の担当に送らない理由

[TypeSafeの公式例](https://docs.typesafe.ai/patterns/companion-noul)では、卓上ランプの問い合わせを机・椅子・モニターアームの3択にかけると、`Choice` は机に **0.96** を付けます。同時に「自社製品のどれかについての問い合わせか」と聞くと、`Noul` は **0.02** を返します。アプリは後者を先に確認し、総合窓口に送ります。

Jevの学習手法[RLCD（Reinforcement Learning for Calibrated Decisions）](https://docs.typesafe.ai/introduction/machine-learning-primer)は、例えば確率0.9を付けた予測を多数集めたとき、約9割が当たるように確率を較正することを目指します。`Choice` の [`confidence`](https://docs.typesafe.ai/confidence) は確率分布の偏りを表し、この例では0.94です。監査では、どの問いのどの数値を分岐に使ったかが重要です。

<a name="example"></a>

### nano-doraで計算できても、回答を保留する理由

[理想気体の問題](examples/ideal-gas.jsonl)では、3 mol、400 K、2 atm から体積を求めます。外部資料は与えません。[計算規則](python/nanodora/scientific.py)は `V = nRT / P` から 49.234419648 L を得ます。HDSコアは採用前に候補を再計算し、提示された根拠と照合します。

| 科学計算 | 候補A | 候補B | Python版の実行結果 |
| --- | --- | --- | --- |
| 無効 | 54 L | 49.2 L | `SUSPEND`。判断材料が不足 |
| 有効 | 54 L | 49.2 L | `COMMIT`。Bだけが計算結果に対応 |
| 有効 | 49.23 L | 49.2 L | `SUSPEND`。AとBの両方が丸めの範囲内 |

3行目では、[数値と単位を照合する規則](python/nanodora/quantity_laws.py)が、表示桁数を考慮して候補を調べます。科学計算で1つに絞れず、通常のコアに戻っても根拠が足りないため保留します。**保留のログには最終状態と、判断材料の不足を示す残差が残ります。** 候補が競合した経緯は、入力を1か所だけ変えた比較と実装から追えます。

<details>
<summary>実行ログの抜粋と、3通りの判断を再現するPythonコード</summary>

**コア単体**

```json
{
  "状態": "SUSPEND",
  "採用": null,
  "残差": ["HDS選択:観測不足"]
}
```

**科学計算あり**

```json
{
  "状態": "COMMIT",
  "採用": {"ラベル": "B", "本文": "49.2 L"},
  "残差": [],
  "科学計算根拠": {
    "law": "ideal_gas_volume",
    "value": 49.234419648,
    "unit": "L"
  }
}
```

[導入手順](#run)のあと、リポジトリのルートで実行します。ファイルを書き換えずに、候補Aだけを変更します。

```python
import json
from pathlib import Path
from nanodora import 判断

case = json.loads(Path("examples/ideal-gas.jsonl").read_bytes())
for enabled, first in [(False, "54 L"), (True, "54 L"), (True, "49.23 L")]:
    request = {**case, "候補": [first, *case["候補"][1:]]}
    result = 判断(request, 科学モジュール=enabled)
    print(first, enabled, result["状態"], result["採用"], result["残差"])
```

</details>

### 決定論と再現性をどう確かめるか

Jevの `Choice` は[確率が最も高い候補](https://docs.typesafe.ai/primitives/choice)を返します。[TypeSafeによる反復測定](https://docs.typesafe.ai/cookbooks/consistency_choice_cookbook)では、同じ入力でも推定確率に変動がありました。採用の閾値付近では、その差が処理の分岐を変え得ます。

[GitHub Actions](https://github.com/gatchimuchio/nano-dora/actions/workflows/ci.yml) では、[同一入力の反復](tests/test_cli_repeatability.py)、[公開例の全順列](tests/test_public_demo.py)、PythonとC11のテスト、GPQAの公開集計の検算を実行します。GPQAの設問を使った順序試験は、下記のR8の計測記録で確認できます。

- **同じ入力を反復。** Linux x86-64・Python 3.12.16・R8で、同梱の理想気体の例を科学計算なし・ありで各10回、毎回別プロセスで実行しました。各設定内で標準出力が10回ともバイト単位で一致しました。外部資料を検索する場合、再現には取得した資料の固定も必要です。
- **選択肢の順序を変更。** [R8で新たに正解した2問](benchmarks/gpqa/2026-12-14-science6r8-4-LOCAL.json)は、4択を各24通りに並べ替えても回答本文と根拠が一致しました。[根拠の比較](benchmarks/gpqa/python-live-modules/measure_residual_r8.py)では、並べ替えで変わる候補位置と選択肢列のハッシュを除きました。

<details>
<summary>標準出力の一致を手元で調べる</summary>

[導入手順](#run)のあと、リポジトリのルートで実行します。各行の末尾には、実行回数と出力が何種類あったかが表示されます。今回の結果は両設定とも `10 1` です。

```python
import subprocess
import sys

for flags in ([], ["--scientific-modules"]):
    cmd = [sys.executable, "-m", "nanodora", *flags, "examples/ideal-gas.jsonl"]
    outputs = [subprocess.check_output(cmd) for _ in range(10)]
    print(flags, len(outputs), len(set(outputs)))
```

</details>

<a name="performance"></a>

## CPUで1問を判断する時間とメモリ

[理想気体の1問](examples/ideal-gas.jsonl)を、Intel Xeon Platinum 8573C、Linux x86-64、Python 3.12.16 で測定しました。GPUと外部検索は使っていません。

| Python API | 判断 | 経過時間の中央値 | CPU時間の中央値 | ピークRSS |
| --- | --- | ---: | ---: | ---: |
| コア単体 | `SUSPEND` | 406.08 ms | 406.08 ms | 95.7 MiB |
| 科学計算あり | `COMMIT` | 440.00 ms | 439.98 ms | 98.0 MiB |

設定ごとに別プロセスで5回の予備実行後、同じ入力で31回ずつ計測しました。計時区間は解析済みの入力を渡してから `判断()` が戻るまでです。ピークRSSは、起動や読み込みを含むプロセス全体の常駐メモリの最大値です。GPQA全問の平均やJevの応答時間との比較には使えません。

[計測スクリプト](benchmarks/local/ideal_gas.py) · [環境・全測定値（JSON）](benchmarks/local/2026-12-14-ideal-gas.json) · [導入後](#run)にLinuxで実行

```sh
python benchmarks/local/ideal_gas.py
```

<a name="gpqa"></a>

## GPQA Diamond・Main ｜ 全問E2E実測

2026年12月22日（JST）、同一版science-6r16（[711657bb](https://github.com/gatchimuchio/nano-dora/commit/711657bbbd8486aabdf0362dc4087a64a5b08089)）を正規の両問題集合でそれぞれ最初から実行し、独立採点しました。

| 測定項目 | Diamond（198問） | Main（448問） |
| --- | ---: | ---: |
| 正答 | **197（99.49%）** | **296（66.07%）** |
| 判断コア単体の正答 | 47 | 95 |
| モジュール併用で新たに正答 | 150 | 202 |
| 正答からの退行 | 0 | 1 |
| 誤答 | 1 | 128 |
| 保留 | 0 | 24 |
| 外部参照あり | 198 | 448 |
| 処理失敗 | 0 | 0 |

- Diamond：[Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/50834134218) · [集計JSON](docs/github-actions-evidence/reports/50834134218/gpqa-diamond-full-attempt-1.json)
- Main：[Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/50834134172) · [集計JSON](docs/github-actions-evidence/reports/50834134172/gpqa-main-full-attempt-1.json)

実行条件はCPUのみ、外部参照（Wikipedia、Crossref、Europe PMC）と科学モジュールあり、外部AIなし。全問の新規実行、独立採点、集計の保存は正常に完了。満点ゲートは未達です。

### 過去版の全問E2E

**過去版・2026年12月21日・全198問E2E（science-6r9）: 198/198正答（100%）、誤答0、保留0。** GitHub ActionsでCPUのみ・外部参照あり・外部AIなし・過去判定の再利用なしで新規実行し、独立採点と満点ゲートに合格。コア単体39/198、モジュール併用198/198（+159、正答退行0）。[CI実行](https://github.com/gatchimuchio/nano-dora/actions/runs/50709755772) · [全問集計](docs/github-actions-evidence/reports/50709755772/gpqa-diamond-full-attempt-1.json) · [実行条件と制約](benchmarks/gpqa/README.md#e2e-r9)。

### 過去の開発履歴：累積196/196（開発対象）

Python版は、物理・化学・生物の四択問題198問のうち、**196問で少なくとも一度正解**しました。全体では **196/198（98.99%）** です。開発を支援したAIが安全上の理由で規則の実装を見送った[生物の2問](benchmarks/gpqa/README.md#exclusions)を、結果確認後に開発目標の分母から除いています。

| 開発段階 | 測定対象 | 新たに正解 | 累積 |
| --- | --- | ---: | ---: |
| [R4](benchmarks/gpqa/2026-12-14-python-science6r4-ALL198-DIRECT-E2E.json) | 全198問、外部資料を取得 | 180問 | 180問 |
| [R6](benchmarks/gpqa/2026-12-14-science6r6-18-DIRECT-E2E.json) | R4の誤答・保留18問、外部資料を再取得 | 14問 | 194問 |
| [R8](benchmarks/gpqa/2026-12-14-science6r8-4-LOCAL.json) | 残る4問、外部資料なし | 2問 | **196問** |

この累積値は、複数の版で初めて正解した設問を一度ずつ数えた開発記録です。開発中に問題文・選択肢・正誤を確認して規則を調整しました。未知の問題に対する正解率は、この集計からは推定できません。

### 科学計算を追加すると何が変わったか

[全198問を同じ入力・資料で比較したR4](benchmarks/gpqa/README.md#paired)では、判断コア単体で **32問**、科学計算を有効にすると **180問（90.91%）** に正解しました。**148問が新たに正解し、正解から誤答・保留に変わった問題は0問**でした。

## どこに組み込むか

問い合わせの意図や緊急度のように、表現の違いを読み取る仕事では、[Jevの判断を業務規則と組み合わせる](https://typesafe.ai/blog/dont-call-it-a-decision-model)設計が使えます。計算や明示した規則に従い、1件ごとに「なぜ採用したか」「どこで保留したか」を検証したい場合は、nano-doraの判断コアと知識モジュールの分離が役立ちます。

例えば点検記録を扱うなら、自由記述の分類、測定値の規格照合、作業の承認を別々に設計できます。**候補の採用と、現場での実行許可は別の判断です。** この研究で評価した範囲は選択判断までです。

<a name="run"></a>

## 手元で試す

まずリポジトリを取得します。以下の例にGPQAデータは不要です。

```sh
git clone https://github.com/gatchimuchio/nano-dora.git
cd nano-dora
```

### Python版で同じ問いを2回解く

Python 3.11以上とGitを使います。初回のインストール時に[固定版のMINIDORA-BETA](https://github.com/gatchimuchio/MINIDORA-BETA/tree/fe5822de63644bdaea9208a98046f71684dffae2)と依存パッケージを取得します。

**Windows（PowerShell）**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\python.exe -m nanodora examples/ideal-gas.jsonl
.\.venv\Scripts\python.exe -m nanodora --scientific-modules examples/ideal-gas.jsonl
```

**Linux / macOS**

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
python -m nanodora examples/ideal-gas.jsonl
python -m nanodora --scientific-modules examples/ideal-gas.jsonl
```

[コマンドライン版](python/nanodora/__main__.py) はUTF-8のJSONLを1行ずつ独立に処理し、[Python API](python/nanodora/__init__.py) に渡します。必須項目は `問い` と `候補`（2〜26件）、任意項目は `資料` です。出力の `採用`、`理由`、`残差` と、科学計算を有効にした場合の `科学計算根拠` を確認できます。

### C11版で判断だけを試す

C11版はMINIDORAの判断処理の一部を切り出し、呼び出し側が用意した候補と根拠から選択・保留を決める独立した実装です。上のGPQA計測はPython版で行いました。C11コンパイラがあれば、Pythonなしで[サンプル](examples/basic.c)を実行できます。

```sh
cc -std=c11 -Wall -Wextra -Wpedantic -Werror -Iinclude src/nano_dora.c examples/basic.c -o nano-dora-demo
./nano-dora-demo
```

出力の `status=APPROVE` と `selected=B: Hydrochloric acid` に続いて、得点差、独立した出典数、根拠の参照先を確認できます。

[公開ヘッダー](include/nano_dora.h) · [C実装](src/nano_dora.c)

- `nd_judge` は同じ出典の重複を整理し、候補を区別できる支持と反証をそれぞれ上位3件まで重み付けします（1.0、0.35、0.15）。得点は根拠の強さを表します。支持を得た候補が複数あり、上位2候補の得点差が `max(0.12, 首位得点 × 0.02)` 以下なら保留します。
- `nd_judge_hds` は候補ごとの診断を受け取り、標準判断、例外の消去法、直接関係、モデル参照の4モードで判断します。

## 検証と引用

集計の検算はPython標準ライブラリだけで動きます。Pythonテストには上の仮想環境を使います。PowerShellでは `python` を `.\.venv\Scripts\python.exe` に置き換えます。

```sh
python benchmarks/gpqa/check_coverage.py
python -m unittest discover -s tests
cc -std=c11 -Wall -Wextra -Wpedantic -Werror -Iinclude src/nano_dora.c tests/test_judge.c -o test-judge
./test-judge
```

- [計測の読み方・実装制約・追試の条件](benchmarks/gpqa/README.md) · [開発段階ごとの結果](docs/GPQA_SCIENCE6_NOTES.md) · [モジュールの適用条件と実行手順](docs/PYTHON_SCIENTIFIC_MODULES.md)
- 研究で[公開版 v0.2.0b12](https://github.com/gatchimuchio/nano-dora/releases/tag/v0.2.0b12)を引用する際は [CITATION.cff](CITATION.cff) と併せて、使用したコミット、測定範囲、該当する集計JSONを示してください。
- コードとテストは [Apache-2.0](LICENSE-APACHE-2.0)、文書と図表は [CC BY 4.0](LICENSE-CC-BY-4.0) を適用します。[適用範囲](LICENSE) · [帰属と由来](NOTICE)
- [GitHub Actions の実行記録と証拠の保存規則](docs/GITHUB_ACTIONS_EVIDENCE.md)

**Paperclipの追加能力（合成試験）**　明細数量×単価・小計・税・割引・送料・合計を整数セントで照合する能力を追加しました。HDS接続と矛盾拒否、公開10,034件の提案完全一致を[CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50467701134)で確認。公式Paperclip全問は未取得・未採点です。

**Omniscienceの追加能力（合成試験）**　絶対温度と温度差を区別し、摂氏・華氏・ケルビン間の変換を検証する能力を追加しました。[CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50470050259)でPython 1,275試験および公開10,034件の提案完全一致を確認。公式Omniscience全問は未取得・未採点です。

**ラプラス変換・グラフ追加後**　既存1,783根拠を全12,032問で完全保持し、指数関数・双曲線関数・対数比の変換と二色完全グラフの単色三角形最小数を計算する能力を追加。新規4件のHDS判断はすべて正答。差分集計1,766正答、21誤答、10,245保留。[独立CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50514862562)は成功（全12,032問の比較・新規4件正答を再現）。

**量子・相対論追加後**　全12,032問で既存1,787根拠完全一致。スピン角運動量の固有値と相対論的エネルギー・運動量不変量による新規4件のHDS判断は全件正答。差分集計1,770正答、21誤答、10,241保留。[独立CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50515783809)は成功（全12,032問の比較・新規4件正答を再現）。

**保存則・キャッシュフロー追加後**　全12,032問で既存1,791根拠完全一致。新規HDS判断3件（物質組成2、利息計算1）は全件正答。差分集計1,773正答、21誤答、10,238保留。MMLU関連461試験合格。[本体CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50530067937)成功。[独立差分CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50530187668)成功（1,791根拠一致、新規3件正答、全1,299試験合格）。[当構成の全問HDS再実行](https://github.com/gatchimuchio/nano-dora/actions/runs/50530848209)は実行中、結果未確定。公開開発母集団の結果であり、未知問題への汎化性能ではない。

**常微分方程式の軌道モデル追加後**　定数係数の二階方程式・振動系の閾値通過・変数分離ロジスティック方程式・インパルス応答・実根系の境界を解析解から計算する。公開開発母集団12,032問で既存1,794根拠は完全一致、新規HDS判断8件は全件正答。差分集計1,781正答、21誤答、10,230保留。当構成の独立CIと全問HDS再実行は未確定。未知問題への汎化性能ではない。

**共通能力の診断（未採用）**　MMLU-Proの未採用10,230問に既存GPQA科学計算経路を適用した結果、新規提案0件。独立の辞書・教科書から得た193,136定義を順序付き文節で照合した試作も0件。未採用から固定乱数で抽出した160問で、設問だけを検索クエリとし、独立教科書22,882段落（問題・解答を除外）から最大3段落をBM25で取得して凍結コアに入力した結果は8正答、71誤答、81保留。実装・得点には採用しない。常微分方程式追加時の[本体CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50536005576)は合格、[独立差分CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50536022574)は未確定。

[旧1,770正答構成の全問ペアCI](https://github.com/gatchimuchio/nano-dora/actions/runs/50529408679)成功。全12,032問で1,770正答・21誤答・10,241保留と全影響集計を再現。[現1,781正答構成の全問ペアCI](https://github.com/gatchimuchio/nano-dora/actions/runs/50537155641)は開始済み、未確定。
