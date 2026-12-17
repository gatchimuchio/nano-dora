# GitHub Actions Run Evidence

Every GitHub Actions run executed for this repository is retained so reviewers can connect the result to its execution record. The repository must not rely only on temporary Actions logs or expiring artifacts.

## Files retained for each run

- Save the complete job log at `docs/github-actions-evidence/logs/<run-id>-attempt-<n>.log`.
- Save any shareable aggregate report produced by the run under `docs/github-actions-evidence/reports/<run-id>/`. If a run produces no report, mark it `not_generated` in the ledger. Do not include raw datasets or encrypted checkpoints.
- Add one record per run to `docs/github-actions-evidence/runs.jsonl`. Include the run ID and attempt, workflow path, run URL, event, branch, source commit, start and completion timestamps, runner OS and architecture, status and conclusion, input hashes, artifact ID and expiration, relative paths and SHA-256 hashes for saved logs and reports, and validation outcome.
- Include both the Actions run URL and repository paths in the same JSONL record so the online record and committed evidence can be cross-checked.
- Treat `reported_workers_max` and `dispatch_limits` as scheduler slot limits. Do not report them as observed simultaneous tasks unless task occupancy was measured separately.

## Checks before committing

Inspect logs and reports for credentials, secret values, question text, choices, answer keys and retrieved source text. MMLU-Pro evidence may retain aggregate metrics and per-question execution status only. Do not commit input data, answer keys, retrieved source text or encrypted checkpoint artifacts. If a run fails or is cancelled, preserve its available logs and reports too. If a log or artifact cannot be retrieved, record the reason, run URL and missing item.

After each run finishes, retrieve its complete log and aggregate artifact with the CLI, verify hashes and measurement results, and finalize its ledger entry. Codex adds this evidence to the repository at work-unit closeout and follows the normal main and recovery-ref procedure. This recordkeeping requirement does not make a successful Actions run sufficient evidence for implementation, QC, QA or release.

Research checks do not run on pushes that change only `docs/github-actions-evidence/`. This prevents saving evidence to main from repeatedly creating new runs that would themselves need to be recorded. `workflow_dispatch` and pushes that include other changes remain in scope.
