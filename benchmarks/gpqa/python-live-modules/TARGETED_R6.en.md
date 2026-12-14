# R6 · Rerun all errors and abstentions from R4

[日本語](TARGETED_R6.md) · [Research overview](../../../README.en.md) · [Measurement guide](../README.en.md) · [R6 report](../2026-12-14-science6r6-18-DIRECT-E2E.json)

The published R4 run left 14 errors and four abstentions. The R6 runner selected those 18 questions. Selection, inference and scoring run in separate processes.

## Requirements

Use Linux, Python 3.12, an authorized `diamond.csv` and the private ledger from the [R4 direct run](../../../docs/PYTHON_SCIENTIFIC_MODULES.en.md#science-6r4). To create a new baseline, run the R4 procedure first. New references may change which questions enter the subset.

Install [R6, version 0.2.0b10](https://github.com/gatchimuchio/nano-dora/tree/205664621afffc8d598b851029d6f49227e76ff5) and activate its environment. Place the CSV in `benchmarks/gpqa/python-live-modules` and run the commands there. Set `OLD` to the R4 ledger and `NEW` to an unused output directory outside the repository. The runner checks its installed source against the `identity.source_sha256` values from the public preflight report.

```bash
export PYTHONHASHSEED=0
export PYTHONPATH="$(python -c 'import nanodora,pathlib; print(pathlib.Path(nanodora.__file__).resolve().parent.parent)')"
OLD=/path/to/science6r4-direct-fresh-live/direct-verdict.private.json
NEW=/path/to/targeted-r6-fresh
python - <<'PYTHON'
import json
from pathlib import Path
source = Path("../2026-12-14-python-science6r6-COVERAGE-PREFLIGHT.json")
pin = Path("science6r6-final-preflight-blind-seal.json")
identity = json.loads(source.read_text(encoding="utf-8"))["identity"]
if pin.exists():
    if json.loads(pin.read_text(encoding="utf-8"))["identity"] != identity:
        raise SystemExit("Source identity mismatch")
else:
    with pin.open("x", encoding="utf-8") as f:
        json.dump({"identity": identity}, f)
PYTHON
python targeted_r6_score.py "$OLD" "$NEW"
python targeted_r6_run.py "$NEW"
python targeted_r6_score.py "$OLD" "$NEW" --report "$NEW/report.json"
```

## What each step checks

1. The first scoring command validates the R4 ledger and writes the input hashes of all errors and abstentions.
2. The runner calls `run_modules_live.infer` and requests fresh references. Both configurations share the same inputs and references. The original question order and choice shuffle are preserved. Inference receives no answer key, previous choices or question numbers.
3. The final scoring command requires a complete set of decisions. It reports the source of each group of decisions, prior outcomes, failures, errors and abstentions in aggregate.

For an interrupted run, add `--resume` to the `targeted_r6_run.py` command with the original code, inputs and output directory. A completed run cannot resume. Keep the dataset, ledgers, individual choices and reference text private.

The rules reflect developer review of questions, options and correctness feedback. Some use conditional approximations. This procedure measures the selected questions only.
