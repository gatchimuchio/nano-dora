# R44 独立多分野知識・関係能力

## 対象・保持条件

- 読み取り基準: nano-dora main `6a811577613981b9090ac8fe61f4c0780a8761a1`（R43）。
- R43の `benchmarks/mmlu-pro/mmlu_r41_registry.py`、`mmlu_r41k_relationships.py`、`mmlu_r40k_natural.py`、`mmlu_concept_graph.py` の公開関係契約を確認した。
- 実設問、実選択肢、正答キー、設問単位の既存判定・スコア結果は入力・調査・実装・試験のいずれにも使用しない。ベンチマークを実行していない。
- 新規知識の照合は、名称・明示別名・全定義特徴・方向付き関係・分類辺に限定する。固定コア、既存能力、採点器、評価集合、キュー、他リポジトリは変更しない。

## 施工量

14領域（biology, business, chemistry, computer science, economics,
engineering, health, history, law, mathematics, other, philosophy,
physics, psychology）それぞれ14概念、計196概念。各概念は独立の定義特徴
2件と型付き方向関係2件を持つ。分類直結196辺、分類の上位辺42件。
R40/R41独立グラフの名称完全一致0件、新規別名との完全一致0件
（R39以前の全資料・全グラフとの意味重複の完全性は未監査）。

## 能力

1. 主語明示の型付き属性取得。
2. 明示方向を保つ関係逆引き。全収録主語で一意であることを要求。
3. 同一主語に対する異なる型付き2関係の論理積。
4. 明示分類辺だけを使用する分類経路証明。分類以外の因果や属性は推移しない。
5. 双方向の厳密な定義照合。2件の全特徴が重複しない語順一致窓になり、残余語が接続詞等に限定されることを検証。
6. 選択肢の肯定文を全体構文で解析し、問われた主語と方向付き述語を検証。
7. 競合、欠損、曖昧な別名、重複候補、曖昧な逆引き、複数の正の候補、否定質問、不明文脈、余計な事実の混入を保留。逆順候補による再検証を自身でも実施する。

## 出典・レビュー範囲

各領域の参照資料名・HTTPS URLを定義し、全件の参照先の構造を検証する。
各証明は対象、領域、参照URL、関係値または実際に一致した定義特徴をJSON根拠として返す。

公開資料の所在・該当分野の内容を以下で確認した（2027-01-03）。
これは196件すべての個別記述を出典本文と照合し終えたことを意味しない。
記述は独立に構成し、各件の一次資料との個別照合は別監査事項として保持する。
参照先が教科書全体・分野索引の場合は特に、個別出典まで確定したと扱わない。
法律は米国法の概念的用語を中心に扱い、個別案件への法的判断を行わない。
健康は基礎生理・解剖・免疫学の教育概念に限定し、診断や治療の指示を含めない。

| 領域 | 検索で確認した公開資料・章 |
|---|---|
| Biology | [OpenStax Biology 2e: Community Ecology](https://openstax.org/books/biology-2e/pages/45-chapter-summary) |
| Business | [OpenStax Principles of Finance: Working Capital](https://openstax.org/books/principles-finance/pages/19-summary) |
| Chemistry | [OpenStax Organic Chemistry: Diastereomers](https://openstax.org/books/organic-chemistry/pages/5-6-diastereomers) |
| Computer Science | [NIST Dictionary of Algorithms and Data Structures](https://xlinux.nist.gov/dads/), [NIST publication](https://www.nist.gov/publications/dictionary-algorithms-and-data-structures) |
| Economics | [OpenStax Principles of Economics: Monopolistic Competition](https://openstax.org/books/principles-economics-2e/pages/10-key-concepts-and-summary) |
| Engineering | [OpenStax: Stress, Strain, and Elastic Modulus](https://openstax.org/books/university-physics-volume-1/pages/12-3-stress-strain-and-elastic-modulus), [MIT OCW: Thermodynamics and Kinetics of Materials](https://ocw.mit.edu/courses/3-205-thermodynamics-and-kinetics-of-materials-fall-2006/) |
| Health | [OpenStax Clinical Nursing Skills: Cardiovascular System](https://openstax.org/books/clinical-nursing-skills/pages/18-2-cardiovascular-system) |
| History | [OpenStax World History: East-West Interactions](https://openstax.org/books/world-history-volume-1/pages/12-2-east-west-interactions-in-the-early-middle-ages) |
| Law | [Cornell LII Wex: Subject-matter jurisdiction](https://www.law.cornell.edu/wex/subject_matter_jurisdiction) |
| Mathematics | [OpenStax Calculus: Mean Value Theorem / Rolle's Theorem](https://openstax.org/books/calculus-volume-1/pages/4-4-the-mean-value-theorem) |
| Other | [OpenStax Introduction to Anthropology: Participant Observation](https://openstax.org/books/introduction-anthropology/pages/2-4-participant-observation-and-interviewing) |
| Philosophy | [Stanford Encyclopedia of Philosophy: Compatibilism](https://plato.stanford.edu/entries/compatibilism/) |
| Physics | [OpenStax University Physics: Relativity summary](https://openstax.org/books/university-physics-volume-3/pages/5-summary) |
| Psychology | [OpenStax Psychology 2e: Social Psychology summary](https://openstax.org/books/psychology-2e/pages/12-summary) |

## 接続契約

1. `benchmarks/mmlu-pro/mmlu_r44k_catalog.py` と
   `benchmarks/mmlu-pro/mmlu_r44k_relationships.py` を新規配置。
2. `tests/test_mmlu_r44k_relationships.py` を新規配置。
3. R43 `mmlu_r41_registry.infer(question, choices, *, numeric_only=False)`
   の既存R41/R42/R43証明・異常・競合・順序逆転チェックを変更しない。
   R43観測記録の既存成功分岐を保持し、その直後の最終 `return None`
   の直前に次の追加だけを行う（同じ変数名を使う）。

```python
        if p is not None or observed(question, reverse) is not None:
            return None
        from mmlu_r44_registry import infer as expanded
        return expanded(question, choices, numeric_only=numeric_only)
```

  返り値は既存契約と同じ `(index, rule, expression, value)` または `None`。
  R44自身でも候補順序逆転を照合し、numeric-onlyは非適用とする。
  先行読解器との順序付き統合、既存証明の保持は上記接続後に別途確認が必要。

## 単独試験

```
python -m unittest discover -s tests -p test_mmlu_r44k_relationships.py -v
```

8試験群すべて成功（約5.3秒）。正の合成確認1,548ケース
（正逆候補を各ケースで別途照合）、全196件の不足定義保留その他の棄却を確認した。
カタログ件数196、定義特徴392、型付き方向関係392、上位分類辺42件。
全問測定は行っていないため、MMLU-Proの得点寄与・退行有無・満点到達は未確定。
