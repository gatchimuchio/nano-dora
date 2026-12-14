# Python版の科学計算モジュール

[English](PYTHON_SCIENTIFIC_MODULES.en.md) · [研究概要](../README.md) · [計測の読み方と2問の扱い](../benchmarks/gpqa/README.md)

凍結MINIDORA-BETAの選択判断コアは変更せず、科学計算を任意の作用として追加する。モジュールは候補と計算根拠を提出し、HDSコアが採否を確定する。モジュールが発火しない場合は、従来の判断経路を使う。C11の部分移植とは別系統。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\python.exe -m nanodora --scientific-modules examples/ideal-gas.jsonl
```

[同梱の理想気体の例](../examples/ideal-gas.jsonl)では、B（49.2 L）を採用する。モジュール有効時は従来の状態・採用・残差とともに `科学計算根拠` を返す。科学計算が採用されなかった場合の値は `null`。各行は独立する。科学モジュールを指定しなければ、従来どおりの入力と出力を保つ。

```jsonl
{"問い":"An ideal gas has amount = 3 mol, temperature = 400 K and pressure = 2 atm. Calculate the volume.","候補":["54 L","49.2 L","48 mL","6 L"]}
```

## 適用範囲

- 80問を出した旧実装 `55463b40` の対象範囲内の計算器と、分野内合議 → 候補支持 → 分野間合議を継承する。旧解決器が形成した数値・成分・記号式を変換で落とさず、出典となるコミットを根拠に残す。旧版の認識パターン・候補支持の限界も引き継ぐ。[旧版ソースの由来](../python/nanodora/_legacy80/PROVENANCE.md)
- 旧経路が採用しない場合に限り、型付きの追加計算器を試す。追加計算器は対象、必要量、仮定、単位を検査し、計算結果に対応する候補が一意のときだけ提案する。旧経路の採用候補を追加計算器で置換しない。
- 追加経路は、SI単位付きの数量制約、代数・次元、溶液平衡、配位・電子数、初等遺伝の確率、組成・分子構造の観測を扱う。コアの採用作用で根拠を再計算して照合する。再実行は独立した原理検証ではない。
- science-5は従来の採用がない場合に、スペクトルと候補構造の照合、立体配置・分子グラフ、原子・電荷収支、芳香環の位置制約、量子演算、天文・相対論、物理モデルの適用条件を追加する。新経路の複数の根拠が別々の候補を支持するなら採用しない。既存コアと旧正本の採用優先順位は変えていない。
- science-6はさらに、量子・天文・回折・二体運動、反応の結合制約・立体化学・スペクトル、電荷・熱量の収支、細胞内観測とデータ解釈を追加する。science-5までの根拠がないときだけ試し、選択肢を逆順にしても選択対象と根拠が一致することを確かめる。新しい根拠が割れるときは従来経路に戻す。形式条件だけを解く場合や、提示候補と整合する狭いモデルを使う場合は、その条件を根拠に残す。
- 通常の選択判断と同じ残差保持の契約に合わせる。影響する座標が記録されていない `未解共参照` は、別途計算根拠が成立した場合に限り採用を妨げず、`未解のまま保持した入力残差` に残す。参照先が解決したことにはしない。他の残差や影響先のある共参照はこの扱いに含めない。
- 実行時に外部AIは不要。一般実行では資料を入力として渡す。LIVEベンチでは、同じ問い・参照でモジュールなしとありを計測し、正解は判定を返した後で採点側だけが使う。

テストは仮想環境で `python -m unittest discover -s tests` を実行する。PowerShellでは `python` の代わりに `.\.venv\Scripts\python.exe` を使う。

## LIVEベンチの再現

LinuxとPython 3.12を使う。[ベンチスクリプト](../benchmarks/gpqa/python-live-modules)の `*.py` 一式を非公開の作業用ディレクトリへコピーし、同じ場所に正規の `diamond.csv` を置く。データは同梱しない。上記のようにパッケージをインストールしたPython環境で `PYTHONHASHSEED=0 python -u run_modules_live.py` を実行する。ローカルに途中経過と最終の集計を出力する。外部参照の状態は実行時刻で変わるため、参照の可用性も確認する。

実行環境で中断が起きたら、同じ実装・データ・実行設定で `--resume-from <中断結果.json> --output <新しい結果.json>` を指定する。完了済みの問いは取り直さず、未完了分だけを処理する。公開用の集計は `audit_result.py <完了結果.json> <実行時のscientific.py>` で検算できる。

`run_incremental.py` は同じ設問・基準コアでモジュールを変更した場合の差分試験用。新旧のモジュールを別プロセスで動かし、コア採用の候補または通常判断への復帰が変わった問いは、新しいLIVE取得でOFF／ONの両方を測る。それ以外は変更前の完了済みLIVEペアを再利用する。新規取得と再利用の件数を集計に明記し、差分試験と全問を新規取得した試験を区別する。

`run_compat_delta.py` は `science-3` の完了済みペアを起点にした差分を担当する。運用ログは無関係な再検索を避けるための入力であり、データセットや個票を配布しない。結果集計の `fresh_live_pairs` と `reused_live_pairs` で取得範囲を区別する。

### science-6 全数計測

同じ作業ディレクトリに正規の `diamond.csv` を置き、Linuxで次の3段階を実行する。1段目は外部参照の取得・回復を含めて凍結コアを全198問で毎回動かす。2段目はその一回の取得結果を要求単位で照合しながら再生し、コアの終端と参照ハッシュが一致した同じ入力にモジュールを適用して、HDSの検証・採用を通す。3段目だけが終端結果を正答キーと照合する。

```bash
PYTHONHASHSEED=0 python -u collect_science6_live.py science6-fresh-live
PYTHONHASHSEED=0 python -u replay_science6_live.py science6-fresh-live science6-verdict.private.json
python score_science6_live.py science6-verdict.private.json science6-summary.json
```

中断後は1段目を同じディレクトリ・同じ凍結コードで再実行すると、封印済みの観測を再取得せず未完了だけを進める。生の外部参照、データセット、設問別終端は同梱しない。この二段階実行で再生するのは**今回の取得分**だけであり、前版のLIVE観測は再利用しない。通信が正常終端しても参照が得られないケースは、件数を実行失敗とは分けて集計する。

science-6r2では、同一コホートの参照を固定したまま追加モジュールの効果を分離する。`seal_science6_delta_signatures.py` を旧版・新版の環境でそれぞれ実行し、`replay_science6_delta.py` で不変のHDS実行契約と全問の証明ハッシュを照合する。証明が変わった問だけを取得済みの同じ参照でOFF・ONとも再実行する。`score_science6_delta.py` が引き継いだ問も含む198問を独立採点する。別のLIVE取得を伴う全数再測定と、同一コホートでのこの差分測定は区別する。

science-6r3では、既存の食用穀物変異の限定的な読取り、観測からの同位体・原子数の収支、条件を明示した教科書モデルを追加する。r2の差分に続く再計測は `score_science6r3_same_cohort.py` が元の全数計測からの来歴も監査する。既存の判定を上書きせず、同じコホートと凍結コアを使う。

## science-6r4

[R4のソース](https://github.com/gatchimuchio/nano-dora/tree/b55d1e0bc825b233f8eabd1e289e7e038590192d)を専用の仮想環境にインストールして実行する。science-6r4の追加規則は通常の科学モジュール経路で動作する。明示された測定値からの計算と、観測不足時の条件付きの候補順位付けを根拠上で区別する。全数E2Eの集計では、今回新規に取得した外部参照と同じ入力から、コア単体とモジュールありを各問の同じ実行内で処理する。前の実行の途中結果や候補を引き継がない。

全数直結E2Eは、正規 `diamond.csv` とスクリプトを同じ作業ディレクトリに置き、次の順で実行する。仮想環境を有効にし、使用する `nanodora` の親ディレクトリを取得する。採点器に渡す台帳は非公開の作業入力とし、配布するのは集計のみ。

```bash
export PYTHONHASHSEED=0
export PYTHONPATH="$(python -c 'import nanodora, pathlib; print(pathlib.Path(nanodora.__file__).resolve().parent.parent)')"
python -u run_science6r4_direct_live.py --run-root science6r4-direct-fresh-live --frozen-python-root "$PYTHONPATH"
python score_science6r4_direct_live.py science6r4-direct-fresh-live/direct-verdict.private.json nanoDora-GPQA-science6r4-DIRECT-E2E.json
```

実行が中断した場合は、元の固定Pythonルート・実行ディレクトリ・ハッシュシードを指定し、実行コマンドに `--resume` を付ける。台帳中の完了行は同一実行IDと入力のハッシュを照合して保持し、未完了の問だけを新規参照の取得から処理する。全198問の終端がそろうまで採点しない。

[凍結Pythonコア](https://github.com/gatchimuchio/MINIDORA-BETA/tree/fe5822de63644bdaea9208a98046f71684dffae2) · [従来のコア実測](../benchmarks/gpqa/2026-12-12-python-live-e2e.json)

run_science5_delta.py は完了済み science-4 の198ペアを起点にする。差分版では入力とモジュールのソースをハッシュで固定し、判断が変わった箇所だけを再取得する。GPQAの出題・候補形式を見て入力処理を開発したため、独立した未知問題の評価ではない。実装・推論に正答キーや設問識別子を渡さず、採点器が実行後に正答と照合する。

科学モジュール内の参考資料。スペクトルの基礎はOpenStax『Organic Chemistry』§20.8、天体の概算距離は[NASA Scienceの用語集](https://science.nasa.gov/universe/glossary/)、触媒系の可能性は[Schwerdtfegerら](https://doi.org/10.1021/ma100545q)を参照。粒子・場の概念は[スキルミオン上を伝播する長波長モードの区別](https://doi.org/10.1103/PhysRevD.90.025010)と[摂動的超弦理論のUV領域](https://www.thphys.uni-heidelberg.de/courses/weigand/Strings11-12.pdf)を参照。

## science-6r6 の全数直結実行

公表した18問の計測を追試する場合は、[対象限定の手順](../benchmarks/gpqa/python-live-modules/TARGETED_R6.md)を使う。以下は別途198問を測定する手順。

配布物は [R6](https://github.com/gatchimuchio/nano-dora/tree/205664621afffc8d598b851029d6f49227e76ff5) の Python 版 0.2.0b10。science-6r5 に続けて、観測された免疫現象、定義の矛盾、単一形質の数値比較、物理量、点群、芳香環、転位と化学組成に関するモジュールを追加した。従来の提案がない場合だけ新しいモジュールを呼ぶ。選択肢の逆順で根拠を照合し、HDS が提案を再計算して採用する。変更しなかったコアの参照と判断は、モジュールなしでも別に記録する。

Linux 上で本リポジトリの Python パッケージとその依存をインストールし、正規の diamond.csv を実行スクリプトと同じディレクトリに置く。次のコマンドは作業ディレクトリを benchmarks/gpqa/python-live-modules にした状態で順番に実行する。

```bash
export PYTHONHASHSEED=0
export PYTHONPATH="$(python -c 'import nanodora,pathlib;print(pathlib.Path(nanodora.__file__).resolve().parent.parent)')"
python -u run_science6r6_direct_live.py --run-root science6r6-direct-fresh-live --frozen-python-root "$PYTHONPATH"
python score_science6r6_direct_live.py science6r6-direct-fresh-live/direct-verdict.private.json science6r6-summary.json
```

実行が中断された場合は、同じソースと入力を使い、実行コマンドに --resume を足す。完了済みの台帳では再開できない。別測定には新しいディレクトリ名と集計ファイル名を指定する。配布物は生の設問、個々の解答、参照本文を含まない。

この版は Diamond の出題、選択肢、開発中の正誤フィードバックを見て調整した。出題形式の限定、未指定条件を補う仮定、消去による推定を含む。正答との一致は、各仮定が実験的に実証されたことも、未見の設問で同じ正答率になることも意味しない。根拠の trace と law を併せて確認する。

- 分子点群に関する近似の一つは、理想化した等価な二本の腕を仮定する。想定した点群が選択肢にない場合は、同型な抽象群を代理に用いた。鏡映面の方向や反転中心の有無を含めた分子点群の一致は保証しない。
- 紙面で全候補に共通の炭素数の不整合がある場合、環数一定の条件で水素数も比較する。文字の誤りを仮定した場合は根拠に残す。
- 芳香環の三つの置換位置を評価する形式モデルでは、仮の配向基が働くと仮定した場合の位置関係だけを比べる。反応の実現性や収率は判定していない。
- 観測の欠落から別の測定対象の状態を断定しない。合成参照での候補照合と、各設問で新しく参照を取得する全問直結実行の結果は別に記録する。

## science-6r7 の観測規則

0.2.0b11 では、既存の規則が候補を出さなかったときに、単独の信号を記述した候補と複数の信号の関係を述べた候補を比較する。観測の目的から結果を推定せず、仮定を満たす候補が一意の場合だけ提示する。新しい規則の対象すべてを選択肢の全順列で確認し、その対象だけ直結測定した。

[追加規則の測定手順](../benchmarks/gpqa/python-live-modules/OBSERVATION_R7.md) · [計測結果](GPQA_SCIENCE6_NOTES.md)

前節までの R6 専用コマンドは [R6 のコード](https://github.com/gatchimuchio/nano-dora/tree/205664621afffc8d598b851029d6f49227e76ff5) を使う。

## science-6r8

Python版 0.2.0b12 は、R7までの計算器が採用候補を出さなかった場合だけ次の規則を試す。凍結コア、既存の提案順、採否の再計算は従来どおり。

- [理想化した三点の対称性](../python/nanodora/two_site_symmetry.py) は直線性と両端を交換できるかを区別する。匿名のラベルと個数から補う場合は、等価な二点を仮定し、形状が指定されていなければ非直線を仮定する。仮定と別の形状での帰結を根拠に記録する。[MIT の点群解説](https://web.mit.edu/5.03/www/readings/point_groups/point_groups.pdf)
- [ゲノムと情報源](../python/nanodora/genome_evidence.py) は、遺伝物質そのものを問う場合と、由来を示す情報を問う場合を区別する。複数の候補が同じ条件を満たす場合は提案しない。[NHGRI の用語解説](https://www.genome.gov/genetics-glossary/Retrovirus) · [cDNA の定義](https://www.genome.gov/genetics-glossary/copy-DNA-cDNA)

### 4問に限定した比較の再実行

R6で18問を測定した元の非公開台帳、正規の `diamond.csv`、凍結コアを導入した Python 3.12 環境を使う。スクリプト群とCSVを同じ作業ディレクトリに置き、そこで実行する。`R7` と `R8` は各版の `nanodora` ディレクトリの親を指す。R8 は [739bc50](https://github.com/gatchimuchio/nano-dora/tree/739bc505b03c86ec44085adb23c33e18a91b6612)、R7 は [9c0247a](https://github.com/gatchimuchio/nano-dora/tree/9c0247ac779a0d4ae885abc5b17cf1e0ffbe11f1) を使う。

```bash
export PYTHONHASHSEED=0
LEDGER=/path/to/targeted-r6-fresh/terminal.private.json
R7=/path/to/r7/python
R8=/path/to/r8/python
OUT=/path/to/new-local-run
PYTHONPATH="$R8" python measure_residual_r8.py "$OUT" --prepare "$LEDGER"
PYTHONPATH="$R7" python measure_residual_r8.py "$OUT" --run
PYTHONPATH="$R8" python measure_residual_r8.py "$OUT" --run
PYTHONPATH="$R8" python measure_residual_r8.py "$OUT" --score "$LEDGER" --report "$OUT/summary.json"
```

抽出時は公表済みのR6台帳ハッシュを検査し、対象の入力ハッシュだけを書き出す。各版の推論は別プロセスで行い、採点時に対象、コア、実装、選択肢の全順列の確認件数を再照合する。配布対象は集計のみ。別のLIVE取得で作った台帳には今回の4問との同一性の保証がない。
