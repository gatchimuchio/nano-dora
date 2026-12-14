# nano-dora

### MINIDORAの判断を、小さなCコアで示す

MINIDORAで既に実現しているJEV相当の判断機能を取り出し、依存の少ないC11コードとして動かすリポジトリです。GPQAで示された判断能力を、より小さく読みやすい実装で示すことを目指します。

Pythonの実行経路はC11の移植とは別です。凍結MINIDORA-BETAの判断コアに、[任意の科学計算モジュール](docs/PYTHON_SCIENTIFIC_MODULES.md)を追加できます。

## Python版のGPQA Diamond計測

[R8のローカル比較](benchmarks/gpqa/2026-12-14-science6r8-4-LOCAL.json)では、R6で未正解だった4問に対象を固定した。外部参照なしの同じ条件で、R7は0問正解・4問保留、R8は**2問正解・2問保留**。点群の1問では形状を仮定した。R8の全198問は未測定。[規則の適用条件と再実行](docs/PYTHON_SCIENTIFIC_MODULES.md#science-6r8)

### 過去の外部参照ありの測定

| 計測対象 | コア単体 | モジュール有効 |
| --- | ---: | ---: |
| [science-6r4 全198問](benchmarks/gpqa/2026-12-14-python-science6r4-ALL198-DIRECT-E2E.json) | 32/198 | 180/198 |
| [science-6r6 前回の未正解18問](benchmarks/gpqa/2026-12-14-science6r6-18-DIRECT-E2E.json) | 4/18 | 14/18 |

いずれも新たに外部参照を取得し、同じ入力・参照でコア単体とモジュール有効時を比較した。R6は対象を限定した再測定で、誤答3問、保留1問。R6の全198問の得点は未測定。開発中に問題文、選択肢、正誤を確認して規則を調整しており、条件付きの近似も含む。[計測条件と限界](docs/GPQA_SCIENCE6_NOTES.md) · [対象を限定した再実行](benchmarks/gpqa/python-live-modules/TARGETED_R6.md)

[R7の追加規則の測定](benchmarks/gpqa/2026-12-14-science6r7-observation-DIRECT-E2E.json)は、上記18問に含まれない1問が対象。コア単体0/1、モジュール有効時1/1。

## 実装状態

Cコアは、候補ごとの根拠得点と出典・証明情報を受け取り、次の判断を行います。

- 同じ候補・出典に複数経路の根拠がある場合、direct > fact > document の順に優先
- 同じ出典が複数候補を支える場合、候補間の差がない共通根拠を採用しない
- 上位3件までの独立証拠に、Beta Python版のlow努力重み (1.0, 0.35, 0.15) を適用して集約
- 証明がない候補、未解決の矛盾、僅差、根拠なしは SUSPEND
- 証明があり、十分な差で一意に選べる場合だけ APPROVE
- 優位差が max(0.12, 上位得点の2%) 以下なら SUSPEND
- 対象は標準的な選択判断。例外意図のN-minus-one消去は未実装

score は上流で作られた候補と根拠の一致得点です。確率ではありません。Cコアは判断を返すだけで、外部参照・資料検索・自然言語の意味コンパイル・記憶更新は行いません。C版でGPQAを再測定した結果も、現時点ではありません。

## ビルドと実行

C11コンパイラだけでビルドできます。

~~~sh
cc -std=c11 -Wall -Wextra -Wpedantic -Werror -Iinclude \
  src/nano_dora.c examples/basic.c -o nano-dora-demo
./nano-dora-demo
~~~

テストを実行する場合:

~~~sh
cc -std=c11 -Wall -Wextra -Wpedantic -Werror -Iinclude \
  src/nano_dora.c tests/test_judge.c -o test-judge
./test-judge
~~~

## API

公開ヘッダーは [include/nano_dora.h](include/nano_dora.h) です。呼び出し側は、選択肢と、候補別に整理した根拠得点・出典・証明参照を渡します。結果は APPROVE と選択肢番号、または SUSPEND と理由コードです。

## ライセンス

本リポジトリは成果物の種類ごとにライセンスを分けています。

- C/Pythonコード、テスト、ビルド用ファイル: [Apache-2.0](LICENSE-APACHE-2.0)
- README等の説明文書: [CC-BY-4.0](LICENSE-CC-BY-4.0)

適用範囲は [LICENSE](LICENSE)、帰属表示は [NOTICE](NOTICE) を参照してください。

---
[English](README.en.md)
