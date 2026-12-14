# SPDX-License-Identifier: Apache-2.0
"""Choose a temperature and compare nano-dora's answer to a separate SI calculation."""

import argparse
import json
from pathlib import Path
import sys

from nanodora import 判断


def volume(kelvin):
    # Use SI units, then convert cubic metres to litres.
    litres = 3 * 8.31446261815324 * kelvin / (2 * 101325) * 1000
    return f"{litres:.1f} L"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kelvin", type=int, help="whole kelvins from 100 through 999")
    args = parser.parse_args()
    if not 100 <= args.kelvin <= 999:
        parser.error("choose an integer from 100 through 999")

    # Four consecutive temperatures share the same choices. Only the question changes.
    start = args.kelvin - args.kelvin % 4
    template = json.loads(Path(__file__).with_name("ideal-gas.jsonl").read_bytes())
    request = {
        "問い": template["問い"].replace("400 K", f"{args.kelvin} K"),
        "候補": [volume(t) for t in range(start, start + 4)],
    }
    print(json.dumps(request, ensure_ascii=False))
    result = 判断(request, 科学モジュール=True)
    print(json.dumps(result, ensure_ascii=False))
    reference = volume(args.kelvin)
    print(f"SI reference = {reference}")
    if result["状態"] != "COMMIT" or result["採用"]["本文"] != reference:
        raise SystemExit("The decision differs from the SI reference.")


if __name__ == "__main__":
    main()
