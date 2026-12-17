"""Extract the HLE-MultiChoice v1.1 source subset into private evaluation files.

Use only after the dataset owner has granted access. Never commit source rows,
questions, options, answer keys, or row-level outputs to a public repository.
The extraction is not a reconstruction of AA's undisclosed decline-option wording.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
from pathlib import Path

SOURCE_REPO = "cais/hle"
SOURCE_REVISION = "5a81a4c7271a2a2a312b9a690f0c2fde837e4c29"
SOURCE_FILE = "data/test-00000-of-00001.parquet"
SOURCE_SHA256 = "6d0ee0602e8aea6b159509577e884f48ecac7b8e3f6822a35f51335a446c726a"
METHODOLOGY = "https://artificialanalysis.ai/methodology/decision-index"
EXCLUDED = frozenset({
    "66fc2689b72463921f6c40e8",
    "6702bc770065c2f50235a34e",
    "671aad23ce6e97a55a4d0d47",
    "6722f2b2f3aeb8d4f9cf83ab",
})

def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":")) + "\n")
    path.chmod(0o600)

def main() -> None:
    import pyarrow
    import pyarrow.parquet as pq

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parquet", required=True, type=Path,
                   help="Authorized local copy of the pinned official parquet")
    p.add_argument("--root", type=Path, default=Path(os.environ.get(
        "NANO_DORA_DI_ROOT", Path.home() / "nano-dora-runs/decision-index-v2.1-core")))
    args = p.parse_args()
    source = args.parquet.resolve(strict=True)
    original_hash = sha256(source)
    if original_hash != SOURCE_SHA256:
        raise SystemExit("Source bytes do not match the pinned official file SHA-256.")
    root = args.root.expanduser().resolve()
    if any((a / ".git").exists() for a in (root, *root.parents)):
        raise SystemExit("Private benchmark files must be outside a Git checkout.")
    os.umask(0o077)
    table = pq.read_table(source, columns=["id", "question", "image", "answer_type", "answer"])
    if table.num_rows != 2500:
        raise SystemExit("Unexpected source row count")
    rows = table.to_pylist()
    if len({row["id"] for row in rows}) != len(rows):
        raise SystemExit("Non-unique source IDs")
    pool = [row for row in rows if row["answer_type"] == "multipleChoice" and not row["image"]]
    excluded = {row["id"] for row in pool if row["id"] in EXCLUDED}
    if len(pool) != 513 or excluded != EXCLUDED:
        raise SystemExit("Source pool or AA's published exclusion set does not match.")
    selected = sorted((row for row in pool if row["id"] not in EXCLUDED),
                      key=lambda row: row["id"])
    if len(selected) != 509:
        raise SystemExit("Expected exactly 509 retained questions.")
    inputs, targets = [], []
    for i, row in enumerate(selected, 1):
        q, a = row["question"], row["answer"]
        if not isinstance(q, str) or not q.strip() or not isinstance(a, str) or len(a.strip()) != 1 or not "A" <= a.strip().upper() <= "Z":
            raise SystemExit("Unexpected question or answer schema.")
        request_id = f"hle-{i:04d}"
        inputs.append({"request_id": request_id, "question": q})
        targets.append({"request_id": request_id, "source_id": row["id"], "answer_letter": a.strip().upper()})

    source_dir, input_dir, target_dir = (root / "source/hle", root / "inputs", root / "targets")
    for directory in (source_dir, input_dir, target_dir):
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    private_source = source_dir / Path(SOURCE_FILE).name
    if private_source.exists() and sha256(private_source) != original_hash:
        raise SystemExit("A different private source already exists; do not overwrite it.")
    if not private_source.exists():
        shutil.copyfile(source, private_source)
    private_source.chmod(0o600)
    if sha256(private_source) != original_hash:
        raise SystemExit("Source copy hash mismatch")
    input_path = input_dir / "hle-multichoice-v1.1-source-509.jsonl"
    target_path = target_dir / "hle-multichoice-v1.1-source-509.jsonl"
    jsonl(input_path, inputs)
    jsonl(target_path, targets)
    manifest = {
        "dataset": "HLE-MultiChoice v1.1 source subset",
        "source_repository": SOURCE_REPO,
        "source_revision": SOURCE_REVISION,
        "source_file": SOURCE_FILE,
        "source_bytes": source.stat().st_size,
        "source_sha256": original_hash,
        "methodology": METHODOLOGY,
        "source_rows": len(rows),
        "text_only_multiple_choice_rows": len(pool),
        "official_excluded_rows": len(excluded),
        "retained_rows": len(selected),
        "input_rows": len(inputs),
        "target_rows": len(targets),
        "input_sha256": sha256(input_path),
        "target_sha256": sha256(target_path),
        "pyarrow_version": pyarrow.__version__,
        "source_order": "ascending source ID; request IDs independent of source IDs",
        "decline_option": "official per-question wording unavailable; not appended to source rows",
        "raw_data_publication": False,
        "measurement": "not performed; source extraction only",
    }
    (root / "hle-source-extraction-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2))

if __name__ == "__main__":
    main()
