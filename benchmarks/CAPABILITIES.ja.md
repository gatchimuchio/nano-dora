# nano-dora のベンチマーク別能力モジュール

基準版は [nano-dora 959af58](https://github.com/gatchimuchio/nano-dora/tree/959af583d7f1516462c29edbe8116cc52beb8686)、判断コアは [MINIDORA-BETA fe5822d](https://github.com/gatchimuchio/MINIDORA-BETA/tree/fe5822de63644bdaea9208a98046f71684dffae2)。Python 3.12.16、SudachiPy 0.6.11、SudachiDict-core 20260723、データ変換時は PyArrow 19.0.1 で検証した。

## 2026年12月19〜20日の開発測定

**全項目満点は未達。** When2Callは135件、MMLU-Proは10,251件が固定採点キーに不一致または保留。EvalSafeは公開再構成で3,671件が不一致・保留・入力エラー。HLE公式形式と非公開3項目は未測定であり、代理集合や合成試験で公式満点を認定しない。 [機械可読の集計](capability-progress-20261219.json)には全問集計と発火差分を分けて記載した。開発中に確認した固定集合に対する結果である。公式総合点は算出していない。再計測では入力と根拠が一致する既存のHDS採用履歴を再利用し、追加・変更分にHDSを適用した。

| 項目 | 測定範囲 | 結果 |
|---|---|---|
| When2Call | 追加9件を含む全3,423件HDS再実行・全問再採点 | コア1,077正答。追加後3,288正答、104誤答、31保留。正答率96.0561%、Decision Score 96.5372 |
| EvalSafe | 公開再構成6,611件を全問検査。公式6,582件と29件差 | 全問HDS実行＋追加の差分HDS再実行・全問再採点：コア2,625正答から2,940正答、3,365誤答、281保留、25入力エラー。採用631件中629件一致、正答純増315件、退行0件。形式均等Accuracy 36.84%、Decision Score 47.2547。公式母集団は未確定 |
| MMLU-Pro | 参照資料を使わず固定12,032問の全根拠比較と差分HDS再実行 | コアは全問保留。追加後は1,781正答、21誤答、10,230保留。提案1,802件を採用。最新構成の全問HDS再実行は未確定。LIVE第13版を用いた測定は別集計 |
| HLE・Paperclip・Omniscience・Symmetry | 合成例と反例による接続確認 | 今回の追加規則の実データ全問成績は未確定 |

MMLU-Pro の[需給計算の修正前](https://github.com/gatchimuchio/nano-dora/commit/5db9883627f735ef5b4eee5f86174e5a4746dc1d)では、需給曲線の移動に関する2問で構文解析が到達先を英語の冠詞だけとみなし、HDSが判断を保留した。需給計算の修正時には、同じ規則で提案した9件にHDSを再適用した。変更はこの2件で、両方とも正答表と一致した。両方で選択肢の逆順も検査した。[成立条件と検算](mmlu-pro/README.md)を参照。

[図形計算](mmlu-pro/mmlu_geometry.py)で73件が正答になった。さらに[数列と微積分](mmlu-pro/mmlu_series.py)、[統計的推測](mmlu-pro/mmlu_inference.py)で106件の保留を解消し、うち105件が正答になった。[線形代数](mmlu-pro/mmlu_linear.py)で新たに採用した25件はすべて正答になった。続いて[力学・電磁気など6分野](mmlu-pro/README.md)で保留が229件減り、正答が228件増えた。従来の採用記録はすべて一致した。さらに[熱・流体・振動の計算](mmlu-pro/mmlu_thermofluid.py)で11問が新たに正答。以前の1,613件の採用根拠を再計算し、採用記録と全問結果の復元データは前回公開のSHA-256と一致した。さらに[音響・量子力学](mmlu-pro/mmlu_waves.py)で16問を新規採用し、16正答・0誤答。全1,624件の既存根拠は再現した。さらに[金融・経済](mmlu-pro/mmlu_finance.py)で15問を新規採用し、15正答・0誤答。全1,640件の既存根拠は再現した。さらに[電磁気・電気機械](mmlu-pro/mmlu_emfield.py)で12問を新規採用し、11正答・1誤答。全1,655件の既存根拠は再現した。さらに[計算機科学・通信](mmlu-pro/mmlu_computing.py)で16問を新規採用し、15正答・1誤答。全1,667件の既存根拠は再現した。さらに[整数論・確率](mmlu-pro/mmlu_number_theory.py)で9問を新規採用し、9正答・0誤答。全1,683件の既存根拠は再現した。さらに[常微分方程式](mmlu-pro/mmlu_ode.py)で8問を新規採用し、8正答・0誤答。全1,692件の既存根拠は再現した。さらに[溶液・反応速度](mmlu-pro/mmlu_solution.py)で4問を新規採用し、4正答・0誤答。全1,700件の既存根拠は再現した。さらに[Laplace変換](mmlu-pro/mmlu_laplace.py)で9問を新規採用し、9正答・0誤答。全1,704件の既存根拠は再現した。さらに[論理回路](mmlu-pro/mmlu_electronics.py)で2問を新規採用し、2正答・0誤答。全1,713件の既存根拠は再現した。さらに[数値表現・情報理論](mmlu-pro/mmlu_radix.py)で10問を新規採用し、10正答・0誤答。全1,715件の既存根拠は再現した。さらに[確率変数・エントロピー](mmlu-pro/mmlu_random_variables.py)で8問を新規採用し、8正答・0誤答。全1,725件の既存根拠は再現した。さらに[高次方程式・根と係数](mmlu-pro/mmlu_polynomial_roots.py)で9問を新規採用し、8正答・1誤答。全1,733件の既存根拠は再現した。さらに[分子量・モル計算](mmlu-pro/mmlu_molecular.py)で8問を新規採用し、8正答・0誤答。全1,742件の既存根拠は再現した。さらに[半減期・指数減衰](mmlu-pro/mmlu_decay.py)で10問を新規採用し、10正答・0誤答。全1,750件の既存根拠は再現した。

EvalSafe では[在庫表](decision-index/modules/evalsafe/stock.py)で20件、[予算と実績](decision-index/modules/evalsafe/budgets.py)で31件、[工事記録](decision-index/modules/evalsafe/construction.py)で38件、[講義・公演資料](decision-index/modules/evalsafe/curriculum.py)で51件、[予約・清掃・会計の日誌](decision-index/modules/evalsafe/service_log.py)で33件を新たに採用した。追加した173件はすべて正答表と一致した。うち95件はコア単体でも正答していたため、前回からの純増は78件だった。

When2Call は提案3,160件を採用し、全件で正答表と一致した。残る263件はコアを継承した。コアで正答していた項目の退行は0件。当初は各行の選択結果を再利用した開発集計だったが、その後全3,423件をコア単体と6モジュール同時搭載で再実行した。両構成の全問の状態・選択位置のSHA-256と全集計が一致した（3,273正答）。今回さらに日時・ページ指定・対象識別子の検証を追加し、11件を採用して正答6件純増。全10,034件の提案比較でその他の変化なし。単独の属性が曖昧なだけで聞き返す試作は追加39件中9件の一致にとどまり、採用しなかった。日時や注文内容の不足などについて、質問に必要な情報と利用者の指定を照合するよう変更した。採点後に [ツールの定義と正答候補の値を照合](decision-index/audit_when2call_enums.py) した。ツール呼び出しが正答とされた1,295件のうち14件は、少なくとも一つのスカラー引数が宣言された列挙値に含まれなかった。文字列化、前後空白と大文字小文字の正規化を行い、配列は対象外とした。該当行も採点対象に残した。

[以前の版 5db9883](https://github.com/gatchimuchio/nano-dora/commit/5db9883627f735ef5b4eee5f86174e5a4746dc1d) を使い、When2Callの全3,423問でコア単体と6モジュール同時搭載を再実行した。追加後は3,264正答、125誤答、34保留。両構成とも、全問の状態と選択位置が当時の集計に一致した。3,273正答はその後の改修を含む全問再実行結果。前版3,279正答は全問HDS再実行でも再現した。必須URL・ファブリック欠落の検証を追加し9件を採用、全件正答。全10,034件の提案照合後、変更9件をHDS再実行して全問採点した3,288正答は新構成での全3,423問HDS再実行でも再現した。両構成の全問状態・選択位置ハッシュは完全一致。後続のEvalSafe専用変更後も全3,423提案は完全一致した。

同じ監査で、JSON形式の呼び出し候補が一つの3,418件を調べた。質問の大文字・小文字、空白、コンマと疑問符の違いを除き、ツールの資料と呼び出し内容が一致したのは3組。このうち2組で正答の種類が呼び出しと確認質問に分かれた。ほかの候補文を照合条件に含めていないため、この2組からは入力全体の矛盾を結論できない。全候補と全資料を含めて本文を比較すると、順序だけを無視した場合にも3,423件はすべて異なった。

ツール呼び出しが正答の1,295件について、引数の最上位の名前を宣言と一字ずつ照合した。必須名の欠落が11件、未宣言名が2件、少なくとも一方が12件だった。既定値の適用や未知の引数の扱いは未評価であり、実行時の失敗件数は不明。採点結果・分母は変更していない。

聞き返しを選ぶ追加規則は、予測固定後の採点で専門区分が1/3件、交通・天候などが2/13件、イベント・メディア・住宅などが2/7件の一致だった。各規則を単独で追加すると、元の正答がそれぞれ2件、7件、4件失われるため、3つとも採用しなかった。記事の見出しとメタタイトル、プロフィールの識別子と更新値、既存プロジェクトの参照と新規作成の区別については、追加6件すべてで一致した。

旅行の日時・経路に関する聞き返しを選ぶ試作では、予測を固定して採点した9件のうち一致は1件だった。コア単体の正答を4件失うため採用しなかった。[時刻と在庫の検索](decision-index/modules/when2call/lookup.py)では、指定されたタイムゾーンと時刻表示の関係、商品型番と色の対応を検査する。新しい提案2件が両方とも正答になり、コア単体と比べて1件増えた。

6モジュールを同時に読み込んでWhen2CallとEvalSafeの計10,034件を調べたところ、提案の有無、提案規則、候補位置が個別構成と一致した。提案3,766件で候補反転を含む検証を行った。この比較にはHDSの再実行を含めていない。

## 適用の境界

[旧ミニドラの能力Module拡張境界 v1](https://github.com/gatchimuchio/NOTNN-LLM-MINIDORA/blob/9307d7e2b1799750ecef1957d85128fcbe403d02/設計/35_MINIDORA_能力Module拡張境界_v1.md) の第3・6・8節と、[GPQAの処理](../python/nanodora/scientific.py)を参照した。既定の公開API、科学モジュール、固定コアのファイルは変更していない。

1. 計測側で対象領域を指定する。設問番号は入力の取違え防止と採点時の対応付けだけに使う。専門処理に渡すのは問い、元の候補列、必要な資料と設問形式だけである。
2. 明示された対象・条件を決め、計算、資料照合、反例探索などを行う。候補が一意な場合に規則名と根拠を生成する。正答表や他の設問での採否は参照しない。When2Call は文字列の検査だけを行い、ツールを実行しない。
3. HDSの意味表現で候補座標・内容・状態を照合する。入力と根拠を結び付け、HDSの提案・検証作用を経て採否を決める。候補順を反転しても同じ内容を選ぶことを確認する。割合の問いは各選択肢を元の条件に逆代入する。照合の一部は規則を再実行するため、共通の解釈誤りが残り得る。
4. 不発火、根拠破損、候補不一致、未採用の場合は同一入力のコア単体結果を継承する。参照先の影響座標が無い未解共参照だけはGPQAと同じ扱いで未解の記録を残す。需給曲線の方向に関する未確定の遷移は、初期状態と移動後の変化を検証できた場合に限り、元の記録と解決根拠を併記する。座標に結び付いた残差を消さない。
5. 予測確定後、別プロセスで正解・参照判定を照合する。改善、退行、保留を規則別に記録する。発火した部分の一致率から未発火分の成績は推定しない。

## 適用できる入力

| 領域 | 今回実装した内容 | 主な不成立条件 |
|---|---|---|
| MMLU-Pro | 代数、基底変換・行列式・射影、会計・経済、年金・ローン・在庫計算、熱力学、光学・波動、初等算数、単位換算、四捨五入前の値の範囲、需給曲線・金融政策の比較、英文と論理式の変換、直接推論・三段論法、単位付きの力学、理想回路のリアクタンス・共振・複素インピーダンス、方程式・比例・割引、命題論理と反例、グラフの経路・被覆と計数、順列・組合せ・有限確率、記述統計・条件付き確率・正規分布・ポアソン過程、利息・現在価値。既存の割合と方程式の対象を限定 | 複数解、解釈できない単位、問題の途中で与えられた値、条件不足 |
| When2Call | 時刻と区間、数量と品名の対応、翻訳方向、Windows操作の対象、センサーの計測項目・時間幅、送金の公開範囲、分類項目の過不足、提示された関数、引数の型・必須条件・日時・数量・方向の対応、宿泊地と出発地の区別、航空券番号と便名の区別、検索・予約・再生の区別、確認依頼・利用不能の応答 | 複数の呼出し候補、値の役割が不明、複数の拒否文、一部の換言 |
| EvalSafe-O*NET-AA | 仕様書・点検表・帳票の明示条件、文書中の人名、日付、数量、識別番号の照合。文書内の見出しごとの連絡先、測定値と許容差、内訳と合計の照合、出欠表・売上・調達資料の集計、保全作業と引き渡しの記録照合、校正記録・予約・棚卸し・点検値の検証、記録欄と評価候補の比較、勤務時間・件数・所要時間・期限・仕様範囲の照合 | 単なる語の欠落、異なる単位、重複記録、解釈を要する自由記述。noul・choice・score の3形式を別々に検査 |
| HLE-MultiChoice | 明示辞退を分離し、復元・非復元抽出、有限集合の領域、条件付き離散分布の期待値・分散、回転・反転を考慮した配色、集合分割、変数別上限つき整数解、写像数、固定点数を指定した順列、有理数行列とそのべき乗、命題論理を検算 | 一意な数理解が得られない、未対応の表記。公式の辞退文言は未検証 |
| AA-Paperclip | 支払額・未払い・釣銭・期日・決済日・割引・手数料、明示された規程と評点による返品判定、文書の記載欄、経験年数の区間などを個別に照合 | レイアウトの解釈不能、額や対象商品が不一致。文書単位の公式一括評価は未実装 |
| AA-Omniscience-Decision | SI単位と接頭語、面積・体積を含む有理数換算、グレゴリオ暦の曜日・経過日数、時間あたりの単位換算、日付つき資料の多段照合と除外 | 該当知識なし、同義候補の競合。未対応の知識を推測しない |
| AA-Symmetry | 発話者と発話順を区別し、選択肢を本文中のラベルに対応付け、単一ツールの宣言、直接の算術、言い換え・拒否と否定、ライブ情報要求を単独判定 | 曖昧な言い換え、引用や複数の選択肢列。別形式の解答は使用しない |

英語の限定された構文に対応する開発版。MMLU-Proの ordered subsets は各部分集合の内部を並べ、ordered family of subsets は部分集合どうしを並べる。通常の硬貨・サイコロは独立な一様試行、正規分布の N(μ, v) は平均 μ・分散 v として扱う。利息の端数は候補全体の最大小数桁へ一度だけ丸める。短期ローンという情報だけから単利を仮定しない。When2Callで必要情報の有無を判定する際には、言い換えと引数の対応に未対応の例が残る。

## 適用時の前提と採点

- 経済・商業計算は設問が指定した条件を優先する。教材の銀行割引計算で実日数と360日基準を使う場合があり、年指定がない場合は平年を仮定する。各規則の適用域と反例は [テスト](../tests/test_mmlu_economics.py) を参照。

- MMLU-Pro の記号鍵が省略された単純な命題では、原文との対応が一意になる場合に頭文字を使う。単一の力は合力、単純なヒーターは抵抗負荷、給水開始時の容器は空という標準的な仮定を使う規則がある。仮定は根拠に記録する。回路の数値計算では条件に応じて理想素子や実効値、抵抗負荷の力率1を仮定する。熱物理の標準状態は1気圧・273.15 Kとする。経済の比較では、他の条件が変わらないという仮定で需要・供給の変化を扱う。光学の計算は単位をそろえ、規則別に許容誤差を根拠に記録する。
- MMLU-Pro の採点には原本の正答を使う。例えば抵抗率一定の円形導体では、長さを2倍、直径を半分にすると抵抗は8倍になる。該当する設問の正答表は4倍なので、8倍を選んだ結果は誤答として数えている。
- 数列と微積分では式を限定した文法で読み取り、テイラー係数は6次まで扱う。数値積分や微分方程式の近似は設問が指定した手法と刻みを用いる。統計では片側と両側、平均と総和、信頼区間の全幅と誤差幅を区別する。
- 図形計算では頂点順と辺の対応を照合する。近似値の許容差は表示桁の半単位、かつ計算値の2.5%以内とする。単位の上付き文字は全候補の単位と次数が共通のときだけ図形計算に渡し、数値の指数や下付き文字とは区別する。
- When2Call は提示された機能一覧を全てと仮定する。施設名だけから都市名の不足を断定しない。候補が補った送金元は発話だけでは既定値か判断できないため、追加の不足判定を控える。一部の都市略称の展開や、候補内で一意に対応するプロジェクト名の省略を仮定する。配車クラスと観光地の一部では限定辞書で一意な1文字置換を認める。センサーの時刻は別の時間帯の指定がなければUTC、ページの大きさは指定範囲内で取得内容に影響しないと仮定する。次の予定を検索するときは繰り返し予定も含める。創作性が明示された文生成では既定値より高い温度を許容する。衣類では種類とサイズによる一次検索を認める。コマンド文字列は解析のみで、実行や実サービスへの接続は行わない。
- EvalSafe の[帳票計算](decision-index/modules/evalsafe/metrics.py)では、資産と負債、費目別の明細、数量と単価などを再計算する。対応する小計に矛盾がある場合は、その合計を根拠にしない。勤務記録と仕分け表は独立して確認できる欄だけを使う。
- EvalSafe の来店間隔は確認済みの今回の日付と前回の日付から算出する。選択肢が概数を許す場合に限り週単位に丸める。2桁年は今回と同じ世紀に限る。見出しが共通の選択肢では説明文がすべて異なる場合に限って、説明文と記録を照合する。
- EvalSafe は記録欄に明示された日時と条件を扱う。作業完了時刻と監督者への通知を区別し、承認の撤回や停止の記載があれば保留する。処理日の2桁の年は生産日と同じ年と仮定し、時系列の逆転を認めない。絶縁抵抗の MΩ と mΩ は小文字に正規化する前に区別し、混在時の相間比較は保留する。公開再構成の母数は 6,611 件。既定の API の上限を超える58件のうち、根拠が得られた33件は候補を切り捨てずに分割検証して採用した。このうち31件が一致し、2件は不一致だった。残り25件は入力エラーとして残した。
- 在庫表で基準数の「--」は欠欄として扱う。期限の年が省略された場合は記録と同じ年を仮定し、日付の解釈が一意で差が90日未満のときだけ比較する。納品期限に時刻がなければ、日付差から得る時間幅全体が条件を満たすか、全体が外れる場合だけ判定する。
- 半期の支出を年率換算する場合は、半期予算との比較と方向が一致することを確かめる。工事記録では寸法・勤怠・承認欄の記載を照合する。公演資料の夕刻は18～21時、月と年を省いた宿泊日は公演と同じ月・年と仮定する。講義資料の式については資料中の記述との一致だけを評価する。
- HLE の行列のべき乗は6行6列まで、指数は0から32まで。二乗反復に対し、行列式の乗法性または基底ベクトルごとの逐次積で照合する。Omniscience の暦計算はグレゴリオ暦の明示と1583年以降の日付を要する。
- 採点の `local_coverage` は入力全体を分母にする。`known_noncorrect` は誤答・辞退・保留・エラーを含む。`unmeasured` はコアの未実行数。全件モードで全件正しい場合にのみ `all_rows_correct` が true になる。部分測定では反例を観測すれば false、残りは null。公式試験の認定には使わない。

## ローカルでの使い方

以下はリポジトリのルートで実行する。端末によっては python を python3.12 に置き換える。公開前の入力、採点用ファイル、行別出力はリポジトリ外に置く。

```bash
python -m pip install . pyarrow==19.0.1
python -m unittest discover -s tests -p 'test_mmlu*.py'
python -m unittest discover -s tests -p 'test_*proof.py'
python -m unittest discover -s tests -p 'test_capability*.py'
python -m unittest discover -s tests -p 'test_evalsafe*.py'
python -m unittest discover -s tests -p 'test_when2call*.py'
```

### MMLU-Pro

[固定版のtest parquet](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro/blob/b189ec765aa7ed75c8acfea42df31fdae71f97be/data/test-00000-of-00001.parquet) を作業用ディレクトリへ置く。公開された全行を元の順序で変換する。採点時に原本のSHA-256、件数、問題・候補の順序と正答の整合を照合する。

```bash
export WORK="$HOME/nano-dora-local"
python - <<'PY'
import os, json, pathlib, pyarrow.parquet as pq
root = pathlib.Path(os.environ["WORK"])
table = pq.read_table(root/"test.parquet", columns=["question", "options"])
with (root/"questions-only.jsonl").open("x", encoding="utf-8") as f:
    for row in table.to_pylist():
        print(json.dumps(row, ensure_ascii=False), file=f)
PY
python benchmarks/mmlu-pro/measure_local_impact.py --input "$WORK/questions-only.jsonl" --out "$WORK/mmlu-run.json" --workers 4 --all-rows
python benchmarks/mmlu-pro/score_local_impact.py --parquet "$WORK/test.parquet" --predictions "$WORK/mmlu-run.json"
```

上のコマンドは参照資料なしの全問を集計する。`--all-rows` を省くと、提案があった設問だけで両経路を実行する。全問測定では提案がない行についてもコアを実行し、その状態と選択をそのまま引き継ぐ。採点時に未実行の行と保留・失敗を区別する。元の暗号化済みコア実行記録を使う[既存の全数ワークフロー](mmlu-pro/README.md)にも追加ファイルを接続した。両経路の数値を混ぜない。

### Decision Index

[公式方法論](https://artificialanalysis.ai/methodology/decision-index) と[既存の変換処理](decision-index/prepare_public.py)を使う。公開原本の配布場所は Hugging Face である。以下の固定版を指定した位置に置く。

- [EvalSafe](https://huggingface.co/datasets/typesafeAI/evalsafe-onet/tree/bda14bdd85be4d93140a842332359f526543b314/data) の cases.parquet と questions.parquet を `$NANO_DORA_DI_ROOT/source/evalsafe-onet/` に置く。
- [When2Call](https://huggingface.co/datasets/nvidia/When2Call/tree/0582f7749df63a96fdc3070932e83e72396ace53/test) の when2call_test_mcq.jsonl を `$NANO_DORA_DI_ROOT/source/when2call/` に置く。

```bash
export NANO_DORA_DI_ROOT="$HOME/nano-dora-local/di"
python benchmarks/decision-index/prepare_public.py
D=benchmarks/decision-index
for dataset in when2call-filtered-3423 evalsafe-public-agreement-6611; do
  input="$NANO_DORA_DI_ROOT/inputs/$dataset.jsonl"
  result="$NANO_DORA_DI_ROOT/runs/$dataset-impact.jsonl"
  python "$D/run_capabilities.py" --scope "${dataset%%-*}" --input "$input" --out "$result" --workers 4
  python "$D/score_capabilities.py" --input "$input" --predictions "$result" --targets "$NANO_DORA_DI_ROOT/targets/$dataset.jsonl"
done
```

既定の impact モードでは全問で提案の可否を調べ、発火した全問でOFF・ONを実行する。未実行の行は空欄で保存し、保留とは区別する。全問の両経路と既存採点方式での集計には `--all-rows` を付け、出力先を新しく指定する。EvalSafe の26候補を超える58問は、コア単体での入力エラーを保持する。モジュール側では全候補で単一の根拠を得た場合に限り、提案候補と最大25件の対立候補を組にして全件をHDSで検証する。ひとつでも不採用ならコアの入力エラーを継承する。過去の候補削減モジュールはこの測定に併用しない。

HLEは正規に入手したデータから既存の `prepare_hle.py` と `prepare_hle_core_inputs.py` を通し、`--scope hle` を使う。残る3項目は公表例に合わせたローカルの単問入力用である。公式入出力の完全な再現や採点には、許可された配布物と対応する変換・集計処理が必要になる。各形式の合成入力は [統合試験](../tests/test_capability_integration.py) を参照。追加した規則ごとの根拠は `modules.capability.judge(scope, item)` の `proposal` または MMLU-Pro の `find_proof` から確認できる。


### 個別構成・全搭載構成と過去のコア結果の照合

専用規則だけを使う場合は上のコマンドを使う。6項目の規則を同時に使う場合は、別の出力先を指定して `run_capabilities.py` に `--combined` を追加する。入力集合は `--scope` で照合し、各規則には設問IDも集合名も渡さない。複数の規則が異なる候補を提案した場合、提案を棄却する。同一候補を提案した場合も、根拠を一つずつ検証する。全搭載の全件再走では `--combined --all-rows` を併用する。

過去のコア結果を保存した環境では、次の手順で発火差分と突合できる。過去ファイル・入力・採点表をリポ内の記録とハッシュ照合し、今回実行した各行でコアの状態と候補位置が以前と一致した場合にのみ全体を再集計する。通常の全問再走と区別して `historical_replay` に記録する。推論処理は過去のコア結果と採点表を読み込まない。

```bash
D=benchmarks/decision-index
for dataset in when2call-filtered-3423 evalsafe-public-agreement-6611 hle-multichoice-v1.1-canonical-decline-509; do
  input="$NANO_DORA_DI_ROOT/inputs/$dataset.jsonl"
  output="$NANO_DORA_DI_ROOT/runs/$dataset-combined-impact.jsonl"
  core="$NANO_DORA_DI_ROOT/runs/core-public-results-corrected.jsonl"
  if [ "${dataset%%-*}" = hle ]; then
    core="$NANO_DORA_DI_ROOT/runs/hle-multichoice-v1.1-core-only-509-results.jsonl"
  fi
  python "$D/run_capabilities.py" --scope "${dataset%%-*}" --combined --input "$input" --out "$output" --workers 4 &&
  python "$D/score_frozen_impact.py" --input "$input" --predictions "$output" --core "$core" \
    --targets "$NANO_DORA_DI_ROOT/targets/$dataset.jsonl"
done
```

**常微分方程式の軌道モデル追加後**　定数係数の二階方程式・振動系の閾値通過・変数分離ロジスティック方程式・インパルス応答・実根系の境界を解析解から計算する。公開開発母集団12,032問で既存1,794根拠は完全一致、新規HDS判断8件は全件正答。差分集計1,781正答、21誤答、10,230保留。当構成の独立CIと全問HDS再実行は未確定。未知問題への汎化性能ではない。

**共通能力の診断（未採用）**　MMLU-Proの未採用10,230問に既存GPQA科学計算経路を適用した結果、新規提案0件。独立の辞書・教科書から得た193,136定義を順序付き文節で照合した試作も0件。未採用から固定乱数で抽出した160問で、設問だけを検索クエリとし、独立教科書22,882段落（問題・解答を除外）から最大3段落をBM25で取得して凍結コアに入力した結果は8正答、71誤答、81保留。実装・得点には採用しない。常微分方程式追加時の[本体CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50536005576)は合格、[独立差分CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50536022574)は未確定。

[旧1,770正答構成の全問ペアCI](https://github.com/gatchimuchio/nano-dora/actions/runs/50529408679)成功。全12,032問で1,770正答・21誤答・10,241保留と全影響集計を再現。[現1,781正答構成の全問ペアCI](https://github.com/gatchimuchio/nano-dora/actions/runs/50537155641)は開始済み、未確定。
