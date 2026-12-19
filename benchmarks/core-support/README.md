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
The full-cohort measurement remains an offline reproducibility measurement.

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
  --mode corpus --corpus independent-documents.jsonl --output predictions.jsonl
```

This is a distinct architectural route, not a reinterpretation of past
benchmark-specific proof results. Full official benchmark scores, including
perfect-score acceptance, remain unverified.
