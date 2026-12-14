# R7 · Check the additional observation rule

[日本語](OBSERVATION_R7.md) · [Research overview](../../../README.en.md) · [Measurement guide](../README.en.md) · [R7 report](../2026-12-14-science6r7-observation-DIRECT-E2E.json)

[R6](https://github.com/gatchimuchio/nano-dora/tree/205664621afffc8d598b851029d6f49227e76ff5) and [R7](https://github.com/gatchimuchio/nano-dora/tree/9c0247ac779a0d4ae885abc5b17cf1e0ffbe11f1) use the same fixed core. R7 distinguishes an observed signal at first visibility from overlap with a second signal. The rule leaves absolute timing and the presence of the other signal unresolved. The single eligible question was already correct in R4.

## Measure eligible questions

Place an authorized `diamond.csv` and the Python scripts in this directory together in a private working directory. Install R7 in a Python 3.12 environment on Linux and run these commands there.

```bash
export PYTHONHASHSEED=0
python measure_observation_r7.py observation.private.json
python measure_observation_r7.py observation.private.json --report observation-summary.json
```

The runner includes every question for which the added rule proposes a choice. It checks answer text and supporting evidence across all choice orders, then fetches fresh references for ordinary inference. A separate process scores the sealed decisions.

## Compare proposals and inspect fallback decisions

With the same scripts, run `python seal_science6_delta_signatures.py r6.private.json` in the R6 environment and `python seal_science6_delta_signatures.py r7.private.json` in the R7 environment. Each file must contain the complete decision fingerprints under empty and synthetic references. A file containing only source hashes is insufficient.

```bash
python compare_r7_candidates.py r6.private.json r7.private.json comparison.json
```

If the original targeted R6 ledger is available, run this command in each environment using the R7 diagnostic script and the R6 fingerprint file for both.

```bash
python diagnose_r6_fallback.py /path/to/targeted-r6-fresh/terminal.private.json r6.private.json
```

The diagnostic checks the full set of R6 fallback cases without consulting answer labels. It distinguishes reading the choices, proposing an answer and accepting the proposal. Publication covers aggregates only. The dataset, individual answers and reference text remain private.
