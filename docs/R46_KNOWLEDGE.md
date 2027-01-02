# R46: 14領域の追加知識グラフ（no-measurement）

## 施工差分と実体

R46の追加は、既存R44 196ノード及びR45 1,178ノード（内118元素）を保持した上で、普通概念1,153ノード、方向付き事実2,306件、直接分類辺1,153件、新規分類階層辺210件。統合2,527ノード。別名による増量なし、R44/R45の概念・別名の正規化済み識別子と一致するR46識別子はゼロ。普通概念の定義に再利用する2特徴は方向付き事実と同じ原記述であるため別知識として計上しない。

| 領域 | 新規概念 | 直接事実 |
|---|---:|---:|
| biology | 80 | 160 |
| business | 82 | 164 |
| chemistry | 82 | 164 |
| computer science | 79 | 158 |
| economics | 81 | 162 |
| engineering | 82 | 164 |
| health | 87 | 174 |
| history | 83 | 166 |
| law | 83 | 166 |
| mathematics | 83 | 166 |
| other | 84 | 168 |
| philosophy | 80 | 160 |
| physics | 84 | 168 |
| psychology | 83 | 166 |
| **合計** | **1,153** | **2,306** |

新しい概念範囲：代謝と遺伝子発現、会計の仕訳・財務分析・経営戦略、原子/分子/熱力学・反応・配位、データ構造/文字列/フロー/DB、消費者理論/競争/国際マクロ、材料/熱機械/製造、心循環・免疫・呼吸・腎・内分泌、地域別歴史と制度、民事/刑事基礎手続と憲法・行政、整数/位相/解析/微分方程式/線形代数、社会組織/人口/社会運動/調査、論理/科学哲学/倫理/形而上学、相対論/場/回路/統計物理、記憶・感覚・認知・発達心理。いずれも独自記述の教育的概念、関係または原理で、実ベンチ設問・正答・試験出力を用いない。

## 読取器

`mmlu_r46k_relationships.infer(question, choices, *, numeric_only=False)` → R44/R45と同じ (index, rule, trace, value) 形式または None。

- R44/R45既存レコード・分類辺を保持し、R46とともに照合する。既存だけの証明は新R46成功として返さない。登録順は既存証明を優先する統合側の責任。
- 型付き正引き、唯一の逆引き、同一主体への複数関係連言、階層分類、全必須特徴を独立に充足する定義双方向、明示された肯定文。逆引きでは選択肢外を含む全実体が競合候補。
- 完全な証拠句と定義上の一致だけを使う。部分一致・未知・多義・競合・語彙近接推定による補完なし。明示された属性の欠落を否定根拠にしない。
- 分類の推移は分類にだけ適用。親の機能・原因・性質を子に継承させない。
- 候補索引は必須特徴の語で選別するだけで、意味類似順位付けは使用しない。
- R45の元素記号は通常定義のcasefold対象外。R46は新物質/元素の新規実体を追加していない。
- 選択肢反転の証明一致を内部検証。テキスト長・選択肢数上限。numeric_onlyでは保留。

## 合成試験

`test_mmlu_r46k_relationships.py` は全1,153概念を個別の unittest に割り当て、構造不変条件12件を加えた1,165テスト。全件成功。

- 各事実の正引き2,306件、外側からの選択肢順反転も含め4,612陽性検査。
- 逆引きは2,285唯一証明、21競合の正しい保留。
- 完全定義の識別/説明2,306陽性検査。
- 直接分類及び分類経路2,306陽性検査。
- 全1,153概念の2関係連言が一意に成立。
- 上記12,662陽性検査に独立した推移分類テスト1件を加え、陽性証明トレース等の検査12,663回。
- さらに未知・競合・部分一致・否定方向・入力制約・別名識別・旧レコード保持・旧辺保持・無循環・重複なしを検査。

実ベンチマーク、実設問、正答、評価スコアの参照・測定は一切行っていない。合成試験は実装した規則の成立確認であり、本来の評価対象に対する精度・適用率・改善スコアを表さない。

## 参照先・監査範囲・適用限界

R45と同じ一般の教科領域別参照先を維持した。これらは外部資料の該当範囲を今後の監査に結びつけるためのリンクであり、個別行と個別ページを照合済みという意味ではない。本作業で全1,153件の個別外部照合は実施していない。trace の audit_status は `reference-linked; per-row review not represented`。正規化で識別できる重複は検査し、明白な同義候補も手動削除したが、全領域の潜在的な意味同値を完全証明したという意味ではない。

| 領域 | 監査先 |
|---|---|
| biology | https://openstax.org/details/books/biology-2e |
| business | https://openstax.org/subjects/business |
| chemistry | https://openstax.org/subjects/science |
| computer science | https://xlinux.nist.gov/dads/ |
| economics | https://openstax.org/details/books/principles-economics-3e |
| engineering | https://ocw.mit.edu/courses/3-205-thermodynamics-and-kinetics-of-materials-fall-2006/ |
| health | https://openstax.org/details/books/anatomy-and-physiology-2e |
| history | https://openstax.org/subjects/humanities |
| law | https://www.law.cornell.edu/wex |
| mathematics | https://openstax.org/subjects/math |
| other | https://openstax.org/subjects/social-sciences |
| philosophy | https://plato.stanford.edu/ |
| physics | https://openstax.org/details/books/university-physics-volume-1 |
| psychology | https://openstax.org/details/books/psychology-2e |

概念的な適用範囲に限定する。法は主に米国の一般教科上の分類・手続で、個別法域・時点・事実への適用判断や法的助言ではない。医学は人体の基礎構造・生理・免疫で、個人の症状判断・処置・治療・投薬ではない。歴史の地域・制度・時代は要約レベルに限り、具体的な戦闘行動・死傷者などは収録しない。化学は教科的関係で、危険物の具体製造・使用手順を収録しない。哲学・心理・経済の理論概念は明示モデル/学説に帰属させ、一般世界の無条件な事実に置き換えない。未知の言い換えや暗黙の前提は保留する。
