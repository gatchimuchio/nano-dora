# nano-dora

[日本語](README.md) · **English**　｜　[Results and exclusions](benchmarks/gpqa/README.en.md) · [Scientific modules](docs/PYTHON_SCIENTIFIC_MODULES.en.md) · [Cite this work](CITATION.cff)

**How many more questions can a system answer if we add scientific knowledge and calculation rules while keeping its decision process fixed?** nano-dora studies this question with the MINIDORA judgment core.

## GPQA Diamond | Cumulative coverage of the development set · 196/196 (100%)

The Python system answered **196 distinct questions correctly at least once** across the 198 physics, chemistry and biology questions. That is **196/198 (98.99%)** of the original set. After reviewing the results, the project excluded [two biology questions](benchmarks/gpqa/README.en.md#exclusions) from its development target because the AI assistant used for development declined to implement the corresponding rules on safety grounds.

| Revision | Questions evaluated | Newly correct | Cumulative |
| --- | --- | ---: | ---: |
| [R4](benchmarks/gpqa/2026-12-14-python-science6r4-ALL198-DIRECT-E2E.json) | All 198, with fresh references | 180 | 180 |
| [R6](benchmarks/gpqa/2026-12-14-science6r6-18-DIRECT-E2E.json) | 18 errors or abstentions from R4, with fresh references | 14 | 194 |
| [R8](benchmarks/gpqa/2026-12-14-science6r8-4-LOCAL.json) | 4 remaining questions, without references | 2 | **196** |

The cumulative count credits each question once, at its first correct answer in these runs. Developers used the questions, answer choices and correctness feedback to refine the rules. These results describe progress on those items and do not estimate accuracy on unseen questions.

### What did the scientific modules change?

In the [paired R4 comparison](benchmarks/gpqa/README.en.md#paired), the core alone answered **32 of 198** correctly. Enabling the modules on the same inputs and references yielded **180 of 198 (90.91%)**. **148 decisions became correct, and all 32 previously correct decisions stayed correct.**

- **Separate knowledge from judgment.** Scientific modules propose an answer with supporting evidence. The fixed core uses MINIDORA’s hierarchical decision structure (HDS) to check the proposal. It can abstain when support is insufficient.
- **Inspect the calculation.** The output records the rule, value, unit and applicable assumptions. For both newly correct R8 answers, the selected text and normalized evidence stayed the same across all 24 orderings of each question’s choices.
- **Run inference without an external LLM.** Explicit code implements the decision rules and calculations without neural networks or Transformers. When a benchmark run retrieves external references, the material returned can vary over time.

## Try it locally

Clone the repository. Neither example requires GPQA data.

```sh
git clone https://github.com/gatchimuchio/nano-dora.git
cd nano-dora
```

### Python · Run one question twice

Use Git and Python 3.11 or later. Installation downloads the [pinned MINIDORA-BETA revision](https://github.com/gatchimuchio/MINIDORA-BETA/tree/fe5822de63644bdaea9208a98046f71684dffae2) and dependencies.

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\python.exe -m nanodora examples/ideal-gas.jsonl
.\.venv\Scripts\python.exe -m nanodora --scientific-modules examples/ideal-gas.jsonl
```

**Linux / macOS**

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
python -m nanodora examples/ideal-gas.jsonl
python -m nanodora --scientific-modules examples/ideal-gas.jsonl
```

The [ideal gas example](examples/ideal-gas.jsonl) asks for the volume of 3 mol of gas at 400 K and 2 atm. Both commands use the same input without references. Only the module setting changes.

| Run | Status | Result |
| --- | --- | --- |
| Core only | `SUSPEND` | Insufficient evidence to choose |
| Scientific modules enabled | `COMMIT` | `ideal_gas_volume` computes 49.234419648 L and selects **B (49.2 L)** |

The [Python API](python/nanodora/__init__.py) uses Japanese field names. The [CLI](python/nanodora/__main__.py) processes each UTF-8 JSONL line independently. Supply `問い` (question) and `候補` (2–26 choices), with optional `資料` (references). Read `状態` (status), `採用` (selected answer), `理由` (reasons), `残差` (unresolved information) and, when enabled, `科学計算根拠` (calculation evidence).

### C11 · Inspect an individual decision

The C11 implementation isolates part of MINIDORA’s decision process. It selects an answer or abstains using caller-supplied choices and evidence. The GPQA results above come from Python. The [C example](examples/basic.c) needs only a C11 compiler.

```sh
cc -std=c11 -Wall -Wextra -Wpedantic -Werror -Iinclude src/nano_dora.c examples/basic.c -o nano-dora-demo
./nano-dora-demo
```

Look for `status=APPROVE` and `selected=B: Hydrochloric acid`, followed by the score margin, independent source count and evidence references.

[Public header](include/nano_dora.h) · [C implementation](src/nano_dora.c)

- `nd_judge` reconciles duplicate sources and weights up to three supporting and three refuting records per candidate using weights of 1.0, 0.35 and 0.15. Scores represent evidence strength. When the top two scores differ by at most `max(0.12, leading score × 0.02)`, the function abstains.
- `nd_judge_hds` accepts per-candidate diagnostics and supports four modes covering standard decisions, exception elimination, direct relations and model references.

## Verification and citation

The aggregate check uses only the Python standard library. Run the Python tests in the environment created above. In PowerShell, substitute `.\.venv\Scripts\python.exe` for `python`.

```sh
python benchmarks/gpqa/check_coverage.py
python -m unittest discover -s tests
cc -std=c11 -Wall -Wextra -Wpedantic -Werror -Iinclude src/nano_dora.c tests/test_judge.c -o test-judge
./test-judge
```

- [Measurements, exclusions and reproduction requirements](benchmarks/gpqa/README.en.md) · [Results by revision](docs/GPQA_SCIENCE6_NOTES.en.md) · [Module assumptions and commands](docs/PYTHON_SCIENTIFIC_MODULES.en.md)
- When citing [nano-dora](CITATION.cff), include the commit, measurement scope and corresponding JSON report.
- [Apache-2.0](LICENSE-APACHE-2.0) covers software and tests. [CC BY 4.0](LICENSE-CC-BY-4.0) covers documentation and figures. See [license scope](LICENSE) and [attribution](NOTICE).
