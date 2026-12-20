# Core-owned capability route / コア主体の能力経路

The pinned MINIDORA HDS compiler (with a bounded arithmetic lowering extension) and judgment core own the question,
observation requests, typed computation plan, repeated evaluation, candidate
selection and terminal state. A provider returns reference records with
provenance, not a selected candidate. Calculation executes HDS calculation IR
and returns an observation. A numeric relation capability verifies closed scalar
expressions independently with exact rational arithmetic and compares the
core-issued observation to each numerical candidate. Mismatched lowering,
ambiguous equivalence, units and unsupported expressions produce no such
relation; the existing model owns acceptance. The API creates an isolated judgment session.

Additional capabilities:
- A standard host Web search adapter accepts core-generated queries and returns original source passages and URLs. It does not accept selected answers. The built-in public-reference providers remain available without a host callback when external communication is explicitly enabled.
- Source equations with explicit variable/unit legends are interpreted by a general exact-rational algebra engine. It binds input quantities, isolates one unknown, checks dimensions and substitutes into the original equation. The operation contains no stored domain equations.
- A source-bound fact graph composes explicit universal membership,
  containment and strict-comparison edges; negative, conditional, competing
  and missing evidence are handled separately. No general transitivity is
  assumed for arbitrary predicates. An active core view must retain the
  sources in the proof.
- Complete explicit blank-substitution propositions and labelled document
  fields can be checked against supplied/retrieved text. Field observations
  carry their original line and source. Conflicting values remain open.
- The compiler lowers bounded closed arithmetic expressions into the existing
  calculation ABI, preserving parentheses and operator precedence. The core
  schedules execution, checks the independently computed exact rational,
  and determines acceptance; no candidate enters the calculation.
- Retrieved records are not passed through the old lexical co-occurrence
  scoring action. The adapter binds explicit relation witnesses, distinguishes
  polarity and condition scope, and checks original acquired records even if
  the core evaluates a narrowed view. Conflicting supported hypotheses do not
  produce an external relation. This grammar remains limited.
- Finite physics-law operators compute dimensioned values from the question
  before comparing candidates; the earlier proof route remains separately
  available for regression testing.
- A closed, supplied tool inventory is parsed as declarations, not evidence
  prose or executable instructions. Operation and argument relations use the
  declared schema and request, including explicit mappings, type constraints,
  directional slots and limited missing-field detection. Legacy lexical and
  auxiliary fallback are disabled for this structured-input type. Absence of
  a matching term does not prove inability. A bounded operational class and
  object-domain comparison may supply a scoped capability-gap observation
  when an explicitly closed inventory is present. Generic unresolved
  declarations prevent that inference. The tool is never executed.
- The returned support observations include the positive capability relations
  in the adopted core model, not a separate answer-producing route.
- The full-cohort workflow keeps runs associated with their source commit
  rather than cancelling a complete measurement just because main advances.

- `provided`: supplied documents and tool schemas only; no network, no tools
  invoked.
- `corpus`: indexed independent document records (JSONL with id, title, text,
  source); no corpus is packed into the module. The original records are
  retained. BM25 ranks search results, not answers.
- `live`: explicit opt-in to independent public publication searches through
  the pinned core's standard providers. Entire normalized original questions
  are blocked, but derived queries may contain parts of the question or
  candidates; use only when permitted. The API rejects mixing supplied
  materials with live communication. No benchmark answer services.
- Gold, benchmark identity, question IDs, prior scores, and previous predictions
  are not available to the judgment worker. Score outputs separately.
- Search-budget exhaustion or transport errors are distinct from zero results.
  Evidence absence is not fabricated into an answer.

CLI examples (opt in to the chosen mode):

```bash
python -m nanodora --capabilities questions.jsonl
python -m nanodora --corpus independent-documents.jsonl questions.jsonl
python -m nanodora --live-reference public-questions.jsonl
```

The workflow's optional manual live smoke job checks independent live
transport on one synthetic public question under a two-query budget.
The full-cohort measurement remains a reproducibility diagnostic, not an official external-search score. Public transport may also be plugged into the API using `Web検索供給器(search_callback)`. Actual WebRUN host transport was manually exercised on a non-benchmark example; the callback does not embed ChatGPT credentials or require an LLM.

### Evaluation policy

[AA methodology](https://artificialanalysis.ai/methodology/decision-index) specifies supplied states and probabilistic answers in one call; [MMLU-Pro](https://github.com/TIGER-AI-Lab/MMLU-Pro) publishes a standard inference harness without configured search. Neither establishes equivalence for this engine's independent Web retrieval. `reference_policy.py` prevents live runs for closed tool inventories, private or supplied document cohorts, and requires an explicit diagnostic flag for the public MMLU-Pro cohort. The reference policy is recorded in each sealed manifest and score. Independent corpus and live results are distinct from official scores. A final official result requires organizer-confirmed protocol compliance.

Example:

```python
from nanodora import 判断, 支援設定, 公開参照供給器
result = 判断(
    {"問い": "Which planet has the moons Phobos and Deimos?",
     "候補": ["Mars", "Venus"]},
    支援=支援設定(公開参照供給器(), 外部通信=True),
)
```

```bash
python benchmarks/core-support/run.py --input questions.jsonl \
  --cohort mmlu --mode corpus --corpus independent-documents.jsonl --output predictions.jsonl
```

This is a distinct architectural route, not a reinterpretation of past
benchmark-specific proof results. Full official benchmark scores, including
perfect-score acceptance, remain unverified.

For public MMLU-Pro open-reference engineering diagnostics only (not an official leaderboard score):

```bash
python benchmarks/core-support/run.py --input questions.jsonl --cohort mmlu \
  --mode live --open-web-diagnostic --output live-predictions.jsonl
```

### Reasoning working memory / 推論作業記憶

Each judgment has a fresh source-bound graph, cached proof and attempted
missing-premise queries. A newly acquired independently sourced relation
invalidates cached proofs. On a core-scheduled retrieval, an explicit
unresolved relation can trigger a bounded supplementary lookup of a grounded
intermediate entity and the missing target relation. The lookup result is
returned to the core as original records, not a predicted answer.
Proofs used for adoption obey active-reference scope; contradiction checking
covers all observed originals. No cross-question storage or label memory is
used. This is a finite relation grammar (not general language understanding).

各判断に独立した作業記憶を持たせ、観測関係・中間証明・不足前提の検索を保持する。
新規観測によって証明を無効化し再評価する。コアが予定した観測内で不足前提を
検索し、原資料を返す。設問間で記憶を共有しない。有限の関係文法に限定する。

Equation memory binds source-local symbols by explicit semantic names and
coherent SI units. It retains intermediate results, loads missing equations
using semantic-role queries, and solves connected finite equation networks
by inverse operations or exact simultaneous linear elimination. All selected
equations must be satisfied, with no contradictory, underdetermined or
dimensionally invalid network accepted. The finite ground propositional
memory binds whole premises, supports AND/OR antecedents and multi-step
conclusions, retaining all source spans, and audits conflicts across the
complete derivation. Unobserved premises are not interpreted as false.

A source-clause memory uses a bounded grammar and the original MINIDORA language projection to bind full endpoints, tense and polarity, retain source spans and audit contradictions. Candidate-neutral semantic anchors may be searched on a core-scheduled observation; grammar coverage is not a claim of general natural-language entailment. Explicit universal predicate rules are composed only with independently established individual membership; direct and inherited conflicts are audited. Grounded missing premises can trigger additional bounded searches. Nominal role assertions and explicit top-level classification lists are supported, but nested list items are not automatically elevated to class membership. Diagnostic manifests bind the predicate-memory version.

資料文の意味関係記憶は、有限文法と旧MINIDORAの言語射影を用いて主語・述語・目的語・時制・極性を束縛し、根拠文と矛盾を保持する。コアの観測要求時に候補非依存の意味検索語を使用できる。未対応文法は未解のままとする。

式の作業記憶は原式・中間量・不足した式を保持し、連立演算と原式代入を検証する。
命題記憶は明示的な条件関係の論理積・論理和を処理し、多段の証明に利用する。
どちらも各判断に閉じ、候補や正答を演算の入力にしない。一般自然言語理解の
完成を意味しない。


### Composable calculation capability / 登録演算能力

The installed Python API accepts a tuple of trusted, stateless adapters via
`支援設定(登録能力=(module,))`. Each declares a name/version and returns
`命題観測` (a candidate proposition with a non-empty derivation trace).
The adapter receives only question and candidates. It cannot use the
contract to set a terminal or modify the HDS core. Python code is trusted,
not sandboxed. Conflicting observations abstain instead of voting.
Supplied-document and closed-tool tasks are excluded from this calculation
adapter; their evidence boundary is unchanged. Existing specialist readers
are reused through `specialist_module.py`, with exact input/reversal proof
verification. Adapters may instead implement `記憶観測(question, choices, memory)`.
The per-module, per-judgment journal retains immutable derived values,
input identities and dependencies on prior stages. Repeated reads reuse
the intermediate, conflicting step identities and forward references fail,
and the journal is capped at 128 stages. The existing specialist adapter
now records the computation and its independent input/reversal verification
as distinct dependent stages. The journal is an execution capability,
not additional knowledge or persistent question-answer storage.
The observation is bound to the original kernel bundle and exact formal
question/candidate projection, including candidate identity; normalization
does not sever that binding, and ambiguous projections are rejected.
Their historical specialized admission routes remain intact;
the common-model route has separate measurements and is not guaranteed to
reproduce historical resolutions of compiler residuals.

The full-cohort runner installs this adapter explicitly with
`--specialist-calculations` regardless of benchmark identity. Its manifest
records the capability configuration. The isolated worker receives only
the existing audited calculation source and the question inputs.

登録能力は信頼済み・無状態の演算アダプターに限定し、名前・版・根拠付き命題の
契約で接続する。旧専用の採用経路は保存するが、新経路の成績とは混同しない。
作業記憶は設問ごとに独立し、同一モジュールの観測を再利用する。
競合を投票で解消せず、閉鎖された資料・ツールの評価境界は保持する。
`記憶観測` 契約では演算途中の値・入力・先行段階への依存を不変の
作業記憶へ保持する。同一設問かつ同一モジュール内でのみ再参照できる。
128段階を上限とし、同名の異なる導出・未成立の先行依存を拒否する。
専門演算は計算と再検証を別段階として実行する。原文の候補と正本の
正式射影を照合し、候補識別子を維持する。正規化による不一致を修復するが、
意味損失・曖昧な射影を許可しない。

Prior semantic grammar diagnostic (source commit `815a7fa`): 81 of
12,032 question-only inputs satisfied the finite grammar; all 81 suspended
on the pinned independent five-book corpus (12 fetches, recovery 2).
This is a selected capability diagnostic, not the official cohort score.
No correct answer was established by that diagnostic.

The registered calculation route at `ea70774` completed a selected
capability diagnostic on all 1,802 of 12,032 questions for which the
pre-existing specialist proof reader produced a proposal, without using
gold to select them. Result: 1,585 correct, 20 wrong, 197 suspended.
[Sealed manifest and score](diagnostics/specialist-reconnection.json).
The legacy path is retained because common-model admission is not yet
non-regressive. This is not the official full-cohort score.

Version 2 retested the exact same 1,802 inputs: 1,775 correct, 21 wrong,
6 suspended. All 1,605 previously committed choices remained unchanged.
The journal recorded two stages on each input and 3,604 intermediate reads.
[Sealed aggregate and evidence](diagnostics/specialist-memory.json).
The admission gain is attributable to repairing formal projection binding,
not a controlled memory-only effect. Three meaning losses, two unresolved
state transitions and one ambiguous candidate projection remain.
The scorer and CI aggregation reject mixing adapter versions.

Version 3 adds exact rate/quantity and price-relation ledgers. A question-only
scan of 12,032 inputs identified five new, non-overlapping proposals; each
was independently recomputed and replayed through HDS (5 correct, 0 wrong,
0 suspended). This is selected scope, not a full score.
[Sealed diagnostics](diagnostics/rate-ledger-when2call-full.json).

### Supplied-state capability / 登録資料能力

Install `支援設定(登録資料能力=(module,))` separately from the calculation
contract. A trusted stateless reader implements
`資料観測(question, choices, records, format, memory)`. The records are
the immutable caller-provided references, including an explicitly empty
inventory. This route requires a provided-only state and cannot add external
retrieval. The format is a task input (choice, score, noul, yes_no), not a
benchmark identifier. Original question, alternatives and exact formal
reference states must match the active model. The registered reader and
native typed evidence actions are reconciled; competing observations and
missing evidence are not settled by a lexical-overlap vote.

`document_module.py` uses all six existing Decision Index evidence readers
with applicability checks. It retains a derivation and a separate
reverification stage, checks reversal, rejects the legacy named-choice
lexical proxy, and returns an observation rather than a terminal.
Enable with `--supplied-state --mode provided`. The manifest records its
adapter version, and CI admits only proof-reader source into the isolated
worker, not any labels or benchmark orchestration scripts.

資料能力は原資料と回答形式を受け取り、記憶に導出結果を保持して再検証する。
資料の追加・置換・欠落、および情報源の意味損失は採用根拠にしない。
閉鎖資料・ツール宣言の外部検索は禁止する。候補を削って採用しない。
26候補制約を超える提供資料要求は、全候補に対する一意な根拠を形成し、共通コアの比較群ですべての対立候補を照合する。不成立なら保留する。旧専用経路とは別測定とする。

Applicability-only scan before target access: 3,160/3,423 When2Call and
598/6,611 EvalSafe public-reconstruction questions produced verified reader
observations with the common 26-candidate limit; 58 EvalSafe questions
exceed that limit. These counts are **not** accuracy or completed core
judgments. Full-cohort scoring is separate.

[Applicability report](diagnostics/supplied-state-applicability.json).
An answer-blind selected integration smoke on the first 32 eligible
When2Call inputs and 16 shortest eligible EvalSafe documents completed
32/32 and 16/16 correct respectively. [Sealed score and selection scope](diagnostics/supplied-state-smoke.json).
These are deliberately selected integration tests, not full-cohort scores.

The version 2 supplied-state reader and verified-role binding completed a
separate full 3,423-item When2Call reconstruction: 3,135 correct, zero
wrong, 288 suspended. The original full-route baseline had 3,136 correct,
23 wrong and 264 suspended. The new route must resolve its suspensions; it
has not established a perfect score. [Full run and transition audit](diagnostics/rate-ledger-when2call-full.json).

Version 3 adds an independent constraint ledger for explicit roles, exact
closing lists and pagination obligations. All 10,034 public inputs were
checked for proposal changes: five new When2Call proposals and zero altered
existing proposals. The seven selected suspended items replayed through HDS
with five correct, zero wrong and two suspended. Rejected experimental
branches and sealed diagnostic hashes are recorded [here](diagnostics/constraint-ledger.json).
A full end-to-end retest is required.


### Source-only compilation memory and full-candidate comparison

`資料構文化記憶` is an opt-in local bounded memory (8 entries by default).
It retains exact independently compiled supplied-document text and separate
empty-context invocation modes. Mutable nested compiler products are
deep-copied at the boundary. Questions, alternatives, proofs and terminal
states are never cached. Nonempty history/context and external retrieval
are excluded. The per-judgment diagnostic reports compilation and reuse
counts. Clearing the host memory removes these entries. The runner enables
it only for supplied-state mode; manifest and CI aggregation bind the
source-memory version.

The wide supplied-state adapter requires an observation verified against the
entire input with reversal rechecking before the model runs. Every rival
must then be compared against that same proposition through the ordinary
HDS route inside a window of at most 26 candidates. The window must commit
with the globally verified observation in its evidence trace. It cannot
choose a different proposition. The scorer verifies full candidate coverage
and uses the original zero-based index for such wide judgments. No candidate
is silently removed. Each window is a separate local judgment; the public
single-window API still accepts only 2–26 choices. The runner can process
up to 256 choices with this provided-only adapter.

資料メモリは構文化済み原資料に限定し、設問間で推論結果・正答を
保存しない。原資料変更時は再構文化する。全候補照合は一意な全域根拠と
全比較群のHDS採用を成立条件とし、局所採用で全域を代替しない。

[All 58 wide public-reconstruction inputs](diagnostics/source-memory-wide.json):
31 correct, 2 wrong, 25 suspended; all 33 verified global proposals passed
every comparison window. The remaining 25 have no verified global proof.
The identical 16-item EvalSafe memory retest changed no terminal, candidate,
residual or evidence trace (16/16 correct, 8 compilations, 56 reuse events).
These are focused diagnostics, not a full-cohort perfect score.

### Source-bound definitions and measurement sealing

The definition reader retains original source spans and explicit transfer or
change roles, including ordered endpoints, in per-judgment memory. A
definition must match the complete description or the typed relation;
a shared noun, reversed endpoint or unverified retrieval match is not a
proof. The corpus extractor preserves publisher-authored glossary term /
meaning pairs and excludes exercise content. No benchmark key is loaded.
[Diagnostic](diagnostics/definition-memory-evalsafe-full.json): 25,137
independent source records, 34 applicable residual MMLU-Pro questions,
one newly supported and correct selected item. One existing specialist
overlap retained its terminal and choice. External-reference diagnostic,
not an official score.

A separate historical full integrated EvalSafe reconstruction scored
629 correct, 2 wrong, 5,980 suspended out of 6,611. This is a large
coverage regression relative to the legacy route. The original manifest's
late-captured adapter version conflicts with all 631 committed traces;
the discrepancy is disclosed, not retroactively corrected. This is not
a measurement of current main. The runner captures runtime Python-source
and input/corpus hashes at startup, rechecks them before sealing, and
the scorer rejects shard combinations with inconsistent implementation
digests. This does not certify the native runtime or host environment.

### Evidence admission before conflict aggregation

Coarse native tool suggestions concerning missing arguments and unavailable
operations are hypotheses, not independent documentary evidence. When the
registered supplied-state contract is active, remove their positive
contributions **before** aggregation; exact call evidence, explicit
refutations, and conflicts between verified observations still govern.
All 10,034 public reconstruction inputs were scanned: 211 had a unique
weak native tool relation. All 211 were rerun, yielding 194 correct,
zero wrong and 17 suspended. Compared to the older full route, 182 existing
choices remained identical and 12 suspensions became correct. The same 28
historically suspended inputs were rerun on the immediate parent (28
suspended) and revision (12 correct, 16 suspended). The 16 still exhibit
question-projection semantic loss; no semantic-loss boundary was relaxed.
The full current-cohort retest remains pending.
[Evidence gate and rejected broad reader diagnostics](diagnostics/evidence-gate.json).


### Reversible response-selection input

For a supplied closed tool inventory, a user utterance or structured payload
is the object of response selection, not necessarily an interrogative text.
When the first HDS judgment suspends for question semantic loss, the input
adapter explicitly frames the response-selection task and preserves the
complete original as a canonical JSON string. Only valid inventories (an
explicit empty inventory with a structured proposed call is included) are
eligible. The original reader receives the unmodified source, candidates,
records and format; the native tool relation vector must be unchanged.
The second independent HDS judgment must commit with registered evidence.
No generic semantic-loss exception, external source, answer lookup or
candidate substitution is permitted. The trace stores the original,
reversible framing, digest and initial residuals; the scorer checks them.
[Paired diagnostic](diagnostics/response-task.json).


### Restartable offline full-cohort inference

Use the same input, fixed Python implementation, corpus, mode, budgets,
shard and block size on every invocation, with e.g. `--checkpoint-every 32`.
Each block is committed as a complete directory containing its predictions
and manifest; the original task identities and ordering are checked on
resume. A partial staging directory or old unsealed output is not accepted
as proof of a completed block. A mismatched source/input/corpus digest,
configuration or corrupted block causes rejection. Predictions and targets
never enter a task worker. The final manifest is created only after the
whole shard is complete; if interrupted between final output creation and
manifest publication, an identical reconstruction from all sealed segments
is required. Live source mode is excluded because source content may change.
The digest covers Python source, not a malicious host or native binaries;
worker ordering may change reuse counters. See
[interruption and exact replay tests](diagnostics/checkpoint-replay.json).

### Distribution and sampling models / 分布・標本演算

The fallback specialist model computes interval intersection, conditional Gaussian mass, independent standard-normal square sums, weighted symmetric independent limits, sample location estimates, minimum sample size for two-sided zero-correlation tests, and exponential order expectations. It abstains for unresolved variable identity, incompatible sample counts, unspecified rate/scale conventions, and unmatched displayed precision. The existing specialist route, per-session proof memory and core adoption remain in place. The [four-case diagnostic](diagnostics/distribution-model.json) is separate from full-cohort validation.

明示された分布・変数・条件から演算し、数値候補の表示精度に一致する根拠のみ共通コアに返す。旧専門演算の根拠を保持し、公式の満点とは区別する。

### Retrieved-source compilation memory / 取得資料構文化メモリ

Fixed independent-corpus retrieval may now reuse exact context-free source compilation. The cache is bounded, host-owned and excludes the question, candidates, scoped records, derived observations and live sources. The independent corpus is built from twelve pinned textbooks (47,646 records); the extraction excludes structured exercises, solutions, examples and explicit malformed question cues. It is rebuilt from external sources rather than embedded in the runtime. No accuracy gain is asserted; see [diagnostic](diagnostics/retrieved-source-memory.json).


### Fixed corpus retrieval rank and rejected constraint reader

BM25 uses corpus-local immutable normalizers and IDF weights, and a bounded
top-k heap instead of sorting the complete matching set. The floating-point
operation order and document-order tie breaker are unchanged. No cached
question or response enters the provider. The rank regression compares
original and optimized retrieval, including equal scores, empty matches,
normalization and boundary limits.

The [audit](diagnostics/retrieval-rank-audit.json) records the frozen earlier
full When2Call measurement and the rejected schema-constraint reader. All
22 incorrect trial commitments selected clarification where the evaluation
key selected a tool call; these differences alone do not establish that the
key or the clarification was objectively valid. The reader is not installed,
and no label-dependent override is used. The expanded fixed corpus comparison
is a diagnostic rather than an official benchmark measurement.

固定コーパスの資料統計量のみを保持し、検索順位を一切変更せず探索負荷を低減。
確認質問の試作は全差分測定で不適合となり不採用。正答の埋め込みによる補修なし。


### Typed document-field memory / 型付き記録メモリ

A bounded supplied-document reader preserves the original role, field value,
line and column, separates explicit blank fields from unobserved fields, and
checks compound field presence, calendar intervals, same-unit quantities,
same-field standard ratios and complete scoped ledgers. Generic cross-unit
comparison remains excluded under the existing boundary. The registered
document adapter independently verifies the original and reversed candidate
orders before HDS evaluates the observation. The [paired eight-item
diagnostic](diagnostics/typed-field-memory.json) and complete 10,034-input
proposal regression do not replace full-cohort validation.

資料原文だけから項目・型・位置を構文化して検証し、コアの判断に返す。
欠落を偽と置換せず、既存の単位境界を保持する。

### Integral geometry / 多変数積分・幾何

The specialist adapter derives oriented path integrals, certified graph areas,
section volumes, rectangular flux and polynomial disk/ball moments from independently
bound geometric premises. It retains the operation and source-bound calculation
through the registered specialist reasoning memory. Only one precision-compatible
candidate may become an observation; unsupported geometry is not guessed.
The [diagnostic](diagnostics/integral-geometry.json) covers a complete 12,032-input
applicability scan and a four-input paired HDS delta (0→4 correct, 4→0 suspend).
This is not the complete HDS measurement or evidence of official perfection.

### Grouped count and allocation ledger / 集計台帳

Bind explicit group headings and category rows, enforce a uniform tally encoding
and reconcile every declared count with the independent total. For a complete
option inventory, verify the role allocation and stated share against the total.
All 10,034 public proposals were compared: nine new, 10,025 unchanged. The paired
common-core delta went from nine suspensions to nine correct decisions. The
[diagnostic](diagnostics/group-ledger.json) also records the completed frozen prior
EvalSafe run (6,611 inputs, 629 correct, 2 wrong, 5,980 suspended). No official
full-cohort perfection is claimed.
