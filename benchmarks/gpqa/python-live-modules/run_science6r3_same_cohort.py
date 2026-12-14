# SPDX-License-Identifier: Apache-2.0
"""Replay the frozen science6r3 candidate against the existing 198-case LIVE cohort."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
TRACE = HERE / "science6-fresh-live"
ORIGINAL = HERE / "science6-ALL198-LIVE-verdict-sealed.json"
ORIGINAL_SEAL = HERE / "science6-release-normalized-delta-fingerprints.json"
PRIOR = HERE / "science6r2-ALL198-LIVE-verdict-sealed.json"
PRIOR_SEAL = HERE / "science6r2-normalized-delta-fingerprints.json"
PRIOR_REPORT = HERE / "nanoDora-GPQA-science6r2-ALL198-LIVE-SAME-COHORT.json"
SEAL = HERE / "science6r3-normalized-delta-fingerprints.json"
VERDICT = HERE / "science6r3-ALL198-LIVE-verdict-sealed.json"
REPORT = HERE / "nanoDora-GPQA-science6r3-ALL198-LIVE-SAME-COHORT.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frozen_python_root", type=Path, help="Frozen directory containing nanodora/")
    args = parser.parse_args()
    frozen = args.frozen_python_root.resolve()
    if not (frozen / "nanodora" / "scientific.py").is_file():
        raise SystemExit("Expected frozen nanodora source tree")
    required = (TRACE / "manifest.json", ORIGINAL, ORIGINAL_SEAL, PRIOR, PRIOR_SEAL, PRIOR_REPORT)
    if not all(path.is_file() for path in required):
        raise SystemExit("Prior LIVE cohort records are incomplete")
    if any(path.exists() for path in (SEAL, VERDICT, REPORT)):
        raise SystemExit("Refusing to overwrite a prior r3 output")

    prior = json.loads(PRIOR_REPORT.read_bytes())
    if (prior["verdict_sha256"] != digest(PRIOR)
            or prior["acquisition_manifest_sha256"] != digest(TRACE / "manifest.json")
            or prior["module_verdict_seals_sha256"] != [digest(ORIGINAL_SEAL), digest(PRIOR_SEAL)]):
        raise SystemExit("Prior sealed records disagree with the audited report")
    replay_env = dict(os.environ, PYTHONPATH=str(frozen), PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1")
    score_env = {k:v for k,v in replay_env.items() if k != "PYTHONPATH"}

    def run(script, parameters, environment):
        subprocess.run([sys.executable, "-u", str(HERE / script), *map(str, parameters)],
                       cwd=HERE, env=environment, check=True)

    run("seal_science6_delta_signatures.py", (SEAL,), replay_env)
    identity = json.loads(SEAL.read_bytes())["identity"]
    if identity["version"] != "science-6r3":
        raise SystemExit("Expected a science-6r3 candidate, got another implementation version")
    run("replay_science6_delta.py", (TRACE, PRIOR, PRIOR_SEAL, SEAL, VERDICT), replay_env)
    run("score_science6r3_same_cohort.py",
        (PRIOR, VERDICT, TRACE / "manifest.json", PRIOR_SEAL, SEAL, ORIGINAL, ORIGINAL_SEAL, REPORT),
        score_env)


if __name__ == "__main__":
    main()
