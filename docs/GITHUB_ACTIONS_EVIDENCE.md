# GitHub Actions の実行証拠

このリポジトリで実行する GitHub Actions の各 run は、成功・失敗・取消を問わず、後から結果と実行記録を照合できる形で保存する。Actions の一時ログや期限付き artifact だけを根拠として残さない。

## run ごとに保存するもの

- 完全な job log を `docs/github-actions-evidence/logs/<run-id>-attempt-<n>.log` に保存する。
- run が生成した共有可能な集計 report は `docs/github-actions-evidence/reports/<run-id>/` に保存する。run が report を生成しない場合は台帳で `not_generated` と記録する。生データや暗号化checkpointは入れない。
- `docs/github-actions-evidence/runs.jsonl` に run ごとの記録を置く。run ID、attempt、workflow path、run URL、event、branch、source commit、開始・完了時刻、runner OS・architecture、状態・結論、入力hash、artifact IDと期限、保存したlog/reportの相対パスとSHA-256、検証結果を記録する。
- Actions上の記録とコミット済みファイルを相互参照できるよう、run URLと保存パスを同じJSONL行に含める。
- `reported_workers_max` と `dispatch_limits` はschedulerのslot上限の記録として扱う。taskの実同時稼働数を別途観測していない限り、実際の並列数として報告しない。
- 施工指示が行別予測の保存を求める場合、設問文・選択肢・正解キーを除いた予測だけを認証付き暗号化artifactとして保持する。長期の証拠保存が必要な場合、暗号化envelopeは復号せず別ファイルとして保存し、用途とSHA-256を台帳に記録する。

## 保存前の確認

log と report をリポジトリへ入れる前に、認証情報・秘密値と、対象データの保護対象内容が含まれないことを検査する。MMLU-Pro の run では設問本文・選択肢・正答キー・取得資料本文を保存せず、集計値と設問IDの実行状況だけを残す。リポジトリ内の公開テストfixtureを出力する他のworkflowは、台帳でそのfixture出力を明記したうえで完全logを保存する。

run 完了後にログと集計artifactをCLIで取得し、hashと集計・独立照合を確認して台帳を確定する。失敗・取消も同じ方法で保存し、取得不能なら理由・run URL・未取得物を記録する。暗号化checkpoint artifactは再開用状態を含むためGit管理しない。暗号化された行別予測artifactはcheckpointと区別し、設問・選択肢・正解キーが含まれないことを確認したうえで保全する。

この手順は記録保存の運用条件であり、Actionsの成功だけを実装・実物QC・QA・releaseの合格証拠とは扱わない。記録はCodexが各作業単位の閉包時にリポジトリへ保存し、既存のGit確定・復旧手順に沿ってmainへ反映する。

証拠の保存だけを含むpushではResearch checksを起動しない。これにより、証拠をmainへ保存する操作が新しい記録対象runを繰り返し発生させることを防ぐ。`workflow_dispatch` と、証拠以外の変更を含むpushは通常どおり対象となる。
