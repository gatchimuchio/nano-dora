# Scientific calculation in Python

[日本語](PYTHON_SCIENTIFIC_MODULES.md) · [Research overview](../README.en.md) · [GPQA measurement notes](GPQA_SCIENCE6_NOTES.en.md)

The Python package adds optional scientific calculations to the [fixed MINIDORA-BETA core](https://github.com/gatchimuchio/MINIDORA-BETA/tree/fe5822de63644bdaea9208a98046f71684dffae2). A module can propose a choice and show its calculation. The core makes the final decision. If no proposal is accepted, ordinary decision logic applies. This path runs independently of the C11 implementation and requires no external AI at runtime.

## Run one example

The repository includes this [ideal gas example](../examples/ideal-gas.jsonl) as UTF-8 JSONL. Keep the Japanese field names. The text of a question and its options can be in English.

```jsonl
{"問い":"An ideal gas has amount = 3 mol, temperature = 400 K and pressure = 2 atm. Calculate the volume.","候補":["54 L","49.2 L","48 mL","6 L"]}
```

On Windows, use PowerShell with Python 3.12 and Git installed. The installation fetches a pinned dependency from GitHub.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\python.exe -m nanodora --scientific-modules examples/ideal-gas.jsonl
```

On Linux, run these commands from the repository root.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m nanodora --scientific-modules examples/ideal-gas.jsonl
```

The example should select **B (49.2 L)**. Each nonblank line is an independent request. Omit `--scientific-modules` to use the ordinary core with the same input. To run the Python tests with the installed package, use `python -m unittest discover -s tests` in the active environment. In PowerShell, use `.\.venv\Scripts\python.exe` in place of `python`.

| JSON field | Meaning |
| --- | --- |
| `問い` | Question text |
| `候補` | An ordered list of 2 to 26 choices |
| `資料` | Optional supporting documents. Each needs a unique `識別子` (ID) and `本文` (text). The list can contain up to 64 entries. |
| `状態` | The core selected an answer (`COMMIT`), withheld judgment (`SUSPEND`) or failed (`FAIL`). The command-line interface reports invalid input as `ERROR`. |
| `採用` | Selected `ラベル` (letter) and `本文` (answer text), or `null` if there is no selection |
| `理由` and `残差` | Reasons and unresolved conditions |
| `科学計算根拠` | With modules enabled, the accepted calculation record or `null` if no module was accepted |

See the [public API](../python/nanodora/__init__.py) and [module dispatch](../python/nanodora/scientific.py).

## How a proposal reaches the core

1. The [legacy calculators](../python/nanodora/_legacy80/PROVENANCE.md) come from the earlier 80-answer implementation at `55463b40`. They first seek agreement within each field, match results to choices and then seek agreement across fields. The conversion preserves numbers, components, symbolic expressions and source attribution, along with the earlier limits on pattern recognition and choice matching.
2. When no earlier proposal is accepted, additional calculators check the subject, required quantities, assumptions and units. They propose a choice only when a unique match follows under the stated model. These calculators cover SI quantities, algebra, dimensions, solution equilibria, coordination and electron counts, elementary inheritance probabilities, composition and molecular observations.
3. The science-5 rules add spectral and structural matching, molecular graphs, stereochemistry, atom and charge balances, aromatic positions, quantum operations, astronomy, relativity and conditions on physical models. Conflicting choices prevent acceptance.
4. The science-6 rules run only if earlier paths supplied no evidence. They extend coverage to diffraction, two-body motion, quantum and astronomical calculations, bonding constraints, stereochemistry, spectra, charge and heat balances, and interpretation of observations. A reversed option order must preserve the selected answer and its evidence. Disagreement returns the decision to the ordinary core.

The core recomputes and compares the proposal. This checks consistency within the implementation. Scientific validity still depends on the assumptions in the trace, especially when only the formal conditions or a narrow model fit the choices.

An unresolved reference in the text (`未解共参照`) may remain without blocking a separately supported calculation when the system records no affected field. The output keeps it in `未解のまま保持した入力残差`. This leaves the reference unresolved. Other residuals and references with an identified effect do not receive this exception.

## Choosing a measurement

| Goal | Procedure |
| --- | --- |
| Compare the core with modules on 198 questions using fresh references | [R4 direct run](#science-6r4) |
| Retest only the questions missed or suspended in the R4 run | [R6 targeted procedure](../benchmarks/gpqa/python-live-modules/TARGETED_R6.en.md) |
| Inspect the additional observation rule | [R7 targeted procedure](../benchmarks/gpqa/python-live-modules/OBSERVATION_R7.en.md) |
| Compare R7 and R8 locally on the four original R6 misses | [R8 comparison](#science-6r8), which requires the original private R6 ledger |

### Working environment

Use Linux and Python 3.12 for the benchmark scripts. Install the revision you intend to measure in its own environment. Copy the Python files from the [benchmark directory](../benchmarks/gpqa/python-live-modules) into a private working directory, preserving the helper modules. Place an authorized copy of `diamond.csv` beside the scripts and run commands there. The repository distributes aggregate records. It omits the dataset, individual answers, raw references and private ledgers.

LIVE runs query Europe PMC, Crossref and English Wikipedia. The paired decisions share the same question and references. Inference receives shuffled options without labels identifying the correct answer. Scoring compares completed decisions against the key. Retrieval results can vary with time, so check the provider counters as well as the number of questions with references.

### General and incremental runs

Run `PYTHONHASHSEED=0 python -u run_modules_live.py` for the general paired measurement. The runner saves progress and the final result locally. To continue an interrupted run, keep the same code, data and settings and add `--resume-from interrupted.json --output new-result.json`. Only incomplete questions run again. Check the aggregate with `python audit_result.py completed.json /path/to/scientific.py` using the module source from that run.

- `run_incremental.py` compares old and new modules in separate processes on fixed inputs and a fixed core. When a selected choice or fallback changes, both configurations run again with fresh references. Unchanged items reuse completed pairs.
- `run_compat_delta.py` starts with completed science-3 pairs. Its `fresh_live_pairs` and `reused_live_pairs` fields show how much retrieval was repeated.
- `run_science5_delta.py` starts with 198 science-4 pairs and pins the inputs and module source by hash. It fetches references again only for changed decisions.

### Original science-6 run

The first command runs the core on all 198 questions, including retrieval and recovery. The second replays only those requests, checks that the core decision and reference hashes agree, then submits proposals for verification. The third scores the completed decisions.

```bash
PYTHONHASHSEED=0 python -u collect_science6_live.py science6-fresh-live
PYTHONHASHSEED=0 python -u replay_science6_live.py science6-fresh-live science6-verdict.private.json
python score_science6_live.py science6-verdict.private.json science6-summary.json
```

After an interruption, repeat the first command with the same code and directory to retrieve only the unfinished items. This procedure replays observations from the current collection alone. The report distinguishes a completed request with no references from an execution failure.

### R2 and R3 with fixed references

Run `seal_science6_delta_signatures.py` in each revision's environment. Then `replay_science6_delta.py` checks that the core execution settings stayed fixed and compares the proof hashes for all questions. It repeats both decisions on the original references only where the proof changed. The separate `score_science6_delta.py` scores the entire set, including unchanged decisions.

R3 added a limited interpretation of previously observed crop variation, isotope and atom balances, and conditional textbook models. The scorer `score_science6r3_same_cohort.py` also checks the link to the original 198-question run. These comparisons preserve the same reference set.

## science-6r4

Use [R4 code at b55d1e0](https://github.com/gatchimuchio/nano-dora/tree/b55d1e0bc825b233f8eabd1e289e7e038590192d) for this direct end-to-end run. The added rules distinguish calculations from explicit measurements and conditional rankings under missing observations. The runner obtains new references for every question and computes both decisions in the same run. It carries no previous choices forward.

Activate the R4 environment. The following commands locate the directory containing the installed `nanodora` package and pass that location to the runner.

```bash
export PYTHONHASHSEED=0
export PYTHONPATH="$(python -c 'import nanodora, pathlib; print(pathlib.Path(nanodora.__file__).resolve().parent.parent)')"
python -u run_science6r4_direct_live.py --run-root science6r4-direct-fresh-live --frozen-python-root "$PYTHONPATH"
python score_science6r4_direct_live.py science6r4-direct-fresh-live/direct-verdict.private.json nanoDora-GPQA-science6r4-DIRECT-E2E.json
```

If interrupted, repeat the runner command with `--resume`, the same package, run directory and hash seed. It checks the run ID and input hashes before retaining completed rows. The scorer requires final decisions for all 198 questions. Keep the private ledger if you intend to select the misses for a later run.

[Earlier core measurement](../benchmarks/gpqa/2026-12-12-python-live-e2e.json) · [R4 results](GPQA_SCIENCE6_NOTES.en.md#science-6r4)

## science-6r6

The [R6 implementation at 2056646](https://github.com/gatchimuchio/nano-dora/tree/205664621afffc8d598b851029d6f49227e76ff5) is version 0.2.0b10. It adds rules for interpreting observations, inconsistent definitions, single-trait comparisons, physical quantities, point groups, aromatic rings, rearrangements and chemical composition. Earlier rules retain priority. The system checks the reversed order and recomputes proposals before acceptance.

For the published 18-question comparison, use the [targeted R6 procedure](../benchmarks/gpqa/python-live-modules/TARGETED_R6.en.md). To run a separate full-set experiment with the R6 package installed, use the following commands.

```bash
export PYTHONHASHSEED=0
export PYTHONPATH="$(python -c 'import nanodora, pathlib; print(pathlib.Path(nanodora.__file__).resolve().parent.parent)')"
python -u run_science6r6_direct_live.py --run-root science6r6-direct-fresh-live --frozen-python-root "$PYTHONPATH"
python score_science6r6_direct_live.py science6r6-direct-fresh-live/direct-verdict.private.json science6r6-summary.json
```

Use `--resume` only for an interrupted run with unchanged inputs and code. Start each new measurement with a new directory and report filename.

### Interpreting assumptions

Question wording, options and correctness feedback informed development. Read the `law` and `trace` fields together. A match to the key alone cannot establish an assumption experimentally or predict accuracy on unseen questions.

- One approximation assumes two equivalent arms. If the expected point group is missing from the choices, an isomorphic abstract group serves as a proxy. The proxy does not guarantee agreement on mirror-plane orientation or inversion symmetry.
- When all options share a carbon-count discrepancy, the model also compares hydrogen counts with a fixed ring count. Any assumed typo appears in the evidence.
- A formal model compares three ring positions under an assumed directing group. Feasibility and yield remain outside its scope.
- A missing observation leaves the state of a different measurement open. Checks with synthetic references and fresh LIVE runs have separate records.

## science-6r7

Version 0.2.0b11 compares descriptions of a single signal with claims about the relationship between signals when earlier rules offer no proposal. Only a unique match under the recorded assumption qualifies. The rule avoids inferring a result from the purpose of the observation. The comparison checked all option orders for each eligible question, then measured only those questions directly.

[Observation procedure](../benchmarks/gpqa/python-live-modules/OBSERVATION_R7.en.md) · [R7 results](GPQA_SCIENCE6_NOTES.en.md#science-6r7)

## science-6r8

Version 0.2.0b12 adds two rules after the earlier calculators. It keeps the frozen core, proposal order and verification process unchanged.

- [Three-site symmetry](../python/nanodora/two_site_symmetry.py) distinguishes linearity from the interchangeability of the endpoints. With only anonymous labels and counts, it assumes equivalent endpoints. If geometry is unspecified, it assumes a bent arrangement. The trace records the assumptions and the alternative geometry's consequences. [MIT point groups](https://web.mit.edu/5.03/www/readings/point_groups/point_groups.pdf)
- [Genome evidence](../python/nanodora/genome_evidence.py) distinguishes a question about genetic material itself from one about evidence of origin. It withholds a proposal when several choices meet the same condition. [NHGRI terminology](https://www.genome.gov/genetics-glossary/Retrovirus) · [cDNA definition](https://www.genome.gov/genetics-glossary/copy-DNA-cDNA)

### Repeat the four-question comparison

This procedure checks the exact hash of the **original private R6 ledger** from the 18-question comparison. A newly generated ledger cannot substitute for it. Readers with the public repository can inspect the [comparison code](../benchmarks/gpqa/python-live-modules/measure_residual_r8.py) and [aggregate result](../benchmarks/gpqa/2026-12-14-science6r8-4-LOCAL.json).

Use Python 3.12 with the pinned core installed. Work from the directory containing the R8 scripts and `diamond.csv`. Set `R7` and `R8` to the parent directories of the respective `nanodora` packages from [9c0247a](https://github.com/gatchimuchio/nano-dora/tree/9c0247ac779a0d4ae885abc5b17cf1e0ffbe11f1) and [739bc50](https://github.com/gatchimuchio/nano-dora/tree/739bc505b03c86ec44085adb23c33e18a91b6612). Choose a new output directory.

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

Preparation writes only the selected input hashes to the manifest. Each version runs in its own process. The scorer rechecks the inputs, core, module sources, comparison script and permutation counts before writing the aggregate.

## Scientific references

The modules draw on OpenStax *Organic Chemistry* §20.8 for spectroscopy, the [NASA Science glossary](https://science.nasa.gov/universe/glossary/) for astronomical distance estimates, [Schwerdtfeger and colleagues](https://doi.org/10.1021/ma100545q) for catalyst systems, [long-wavelength modes on a Skyrmion](https://doi.org/10.1103/PhysRevD.90.025010) and [perturbative superstrings in the UV](https://www.thphys.uni-heidelberg.de/courses/weigand/Strings11-12.pdf).
