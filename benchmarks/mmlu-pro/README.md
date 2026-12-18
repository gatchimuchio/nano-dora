# MMLU-Pro | コア基準と専用モジュール

## 固定済みコア単体基準

添付された `nano-dora_MMLU-Pro_CORE_LIVE.zip` の第13版を使い、GPQA科学モジュールを無効にしたコア単体経路で全件を完走した。

| 項目 | 結果 |
| --- | ---: |
| 対象・保存・採点 | 12,032 / 12,032 |
| 独立照合 | 12,032件一致 |
| 正解・誤答 | 1,027・9,273 |
| 明示棄権・失敗 | 1,732・0 |
| 全問正答率 | 8.535572% |
| 有効回答率 | 85.605053% |
| 回答時正答率 | 9.970874% |
| ランダム期待正解数 | 全問 1,334.07、回答した集合 1,133.33 |

基準の[GitHub Actions run](https://github.com/gatchimuchio/nano-dora/actions/runs/50313039467)と完全ログ、集計、照合結果は [`docs/github-actions-evidence`](../../docs/github-actions-evidence/) に保存する。入力ZIPのSHA-256は `20ac6576d39b469d6be5773771568b663898a76816aabc68e74c653cbd070417`。実同時並行数は観測していない。64はschedulerのslot上限としてのみ記録する。

この基準を上書きしない。モジュール比較はこの固定予測との全件ペア比較とし、スコアの改善・低下を同じ12,032件で報告する。

## MMLU-Pro専用モジュール

初版 `MMLU-Pro structured calculation` は、設問文と順序付き選択肢だけを入力に取る。明示された数値式、百分率、和・積、平均・中央値を厳密計算でき、選択肢中の答えが一意に一致する場合にだけ候補を出す。設問ID、カテゴリ、正解、説明、採点情報は規則判定に渡さない。候補が数値でない、単位が混在する、答えが一意でない、または解釈が曖昧な場合は発火しない。

GPQAは専用モジュールの設計参考として統合の形を参照する。旧MINIDORAの[GPQA Diamond E2E記録](https://github.com/gatchimuchio/NOTNN-LLM-MINIDORA/blob/9307d7e2b1799750ecef1957d85128fcbe403d02/%E8%A9%95%E4%BE%A1/GPQA_Diamond_MINIDORA80_Module_E2E_%E6%AD%A3%E6%9C%AC_2026-09-09.md)では、GPQA専用モジュールが発火した55件は55件すべて正解し、全198問ではOFF 29件からON 80件へ改善、回帰は0件だった。55/55は発火した部分集合の結果であり、GPQA全198問の満点を意味しない。[統合実装](https://github.com/gatchimuchio/NOTNN-LLM-MINIDORA/blob/9307d7e2b1799750ecef1957d85128fcbe403d02/src/minidora/%E7%A7%91%E5%AD%A6%E5%B0%82%E9%96%80%E8%83%BD%E5%8A%9B%E7%B5%B1%E5%90%88.py)と同様に、MMLU側も証明候補を既存HDSへ渡し、同一入力で再検証され一意な選択肢だけを採用する。GPQA専用コードや科学ルールはMMLU経路へ読み込まない。

### 初版の全件A/B結果

[GitHub Actions run #3](https://github.com/gatchimuchio/nano-dora/actions/runs/50349135873)で12,032件を完走した。基準の全件予測と同一条件で照合し、検証結果は一致した。

| 指標 | コア単体 | MMLU-Proモジュール接続 |
| --- | ---: | ---: |
| 正解数 | 1,027 | 1,031 |
| 全問正答率 | 8.535572% | 8.568816% |
| モジュール発火・採用 | — | 4 / 4 |
| 発火時正答 | — | 4 / 4 |
| 改善・回帰 | — | 4・0 |

初版は発火率が4/12,032件と低く、スコア差は+4件（+0.033244ポイント）にとどまる。発火時の精度は保てたが、MMLU-Pro全体への効果として十分とは扱わない。全run log、集計JSON、暗号化された行別予測とartifact hashは[`docs/github-actions-evidence`](../../docs/github-actions-evidence/)に保存する。次の開発では、同じ非特権・正解データ隔離・HDS再検証の境界を保ち、MMLU-Pro固有の適用範囲を広げる。

### v2の追加能力（再測定前）

`mmlu-pro-proof-v2`は固定コホート12,032問を完走し、コア単体1,027正解から1,032正解へ+5、回帰0を記録した。7件が発火し、採用7件中5件が正解だった。発火した規則は算術3件、一次方程式3件、百分率1件で、微分・積分・式整理は発火しなかった。測定runは[50356545262](../../docs/github-actions-evidence/runs.jsonl)で、これは開発に使用した同一コホート上の結果であり、未知問題への一般化性能を示さない。

`mmlu-pro-proof-v3`は固定コホート12,032問を完走し、コア単体1,027正解から1,033正解へ+6、回帰0を記録した。8提案を採用し、そのうち6件が正解で、既存の正解を誤答へ変えた例はなかった。追加した数値微分規則は1件だけ発火し、その1件を正しく選択した。正解数の増分は数学カテゴリで+5、工学カテゴリで+1だった。実行記録と集計は[run 50362252291](../../docs/github-actions-evidence/runs.jsonl)、[集計JSON](../../docs/github-actions-evidence/reports/50362252291/mmlu-pro-module-report.json)、暗号化予測は[Actions evidence](../../docs/github-actions-evidence/artifacts/50362252291/)に保存している。v2・v3の規則設計と測定は同一の固定評価コホートを使っており、この結果は未知問題への独立評価ではない。

`mmlu-pro-proof-v3`は、v2の数値計算、一変数多項式の微分・不定積分・式整理、一次方程式に加え、明示された点での単変数数値微分を試みる。数式は許可した構文木演算だけで評価し、選択肢の表示精度に対して一意に一致する場合のみ提案する。未定義点、曖昧な選択肢、未対応表記は棄権する。各提案はHDSへ渡して同じ設問・選択肢上で再検証し、HDSが確定しなければコア予測を維持する。

- `mmlu_pro_proof.py` はMMLU-Pro専用の数値・記号計算規則と証明を定義する。
- `mmlu_pro_hds.py` は候補の再検証・採用をHDS経路へ接続する。
- `mmlu_pro_module_eval.py` は固定コア予測を維持し、発火・検証された場合だけ接続後の判断を置き換える。非発火・検証失敗時は元のコア判断をそのまま使う。
- `score_mmlu_pro_module.py` は推論プロセス終了後に独立実行し、正解キーと照合する。

推論は専用の非特権ユーザーで動き、設問と候補、固定順、コア予測だけを受け取る。ラベル、Parquet、チェックポイント行別記録は別の保護領域に置き、採点は推論終了後に行う。行別A/B出力は認証付き暗号化artifactとして保存し、Gitには集計report、完全なActions log、run台帳を記録する。すべてのActions runは成功・失敗を問わず [`docs/GITHUB_ACTIONS_EVIDENCE.md`](../../docs/GITHUB_ACTIONS_EVIDENCE.md) の手順で記録する。

全12,032件を使うので、この固定test集合は初版の開発・比較対象である。結果はこの集合上の実測であり、未知問題への性能として扱わない。初版は厳密計算に範囲を絞っているため、MMLU-Pro全領域を解くモジュールとは主張しない。発火数、採用数、発火時正答率、改善、回帰、全問スコアを実測して報告する。

## 実行

Actionsを使ったモジュールA/B評価は手動起動する。

```bash
gh workflow run mmlu-pro-module.yml --ref main
gh run list --workflow mmlu-pro-module.yml
gh run watch <run-id>
gh run view <run-id> --log
```

workflowは完走済みコア基準run `50313039467` の暗号化checkpointを固定参照する。解読には既存の `MMLU_CORE_AES_KEY` Actions secretを使う。推論用ユーザーから採点データとチェックポイントを読めないことを先に確認する。reportの基準一致検証が失敗した場合や、入力hashが一致しない場合はスコアを確定しない。
