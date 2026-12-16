"""Handle encrypted MMLU-Pro state and export aggregate-only reports for Actions."""

from __future__ import annotations

import argparse
import hashlib
import hmac
import io
import json
import os
from pathlib import Path, PurePosixPath
import secrets
import stat
import subprocess
import tempfile
import zipfile


SPEC = json.loads(Path(__file__).with_name("checkpoint.json").read_text("utf-8"))
SOURCE_ARCHIVE_SHA256 = "20ac6576d39b469d6be5773771568b663898a76816aabc68e74c653cbd070417"
SOURCE_NAME = "source.zip"
CHECKPOINT_NAME = "checkpoint.zip"
STATE_ARCHIVE_NAME = SPEC["source_archive"]
MAGIC = b"NANO-DORA-MMLU-STATE\x01"
MAX_BUNDLE_BYTES = 64 * 1024 * 1024
MAX_CHECKPOINT_BYTES = 256 * 1024 * 1024


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_limited(path: Path, limit: int) -> bytes:
    size = path.stat().st_size
    require(size <= limit, f"Unexpected file size: {path.name}")
    return path.read_bytes()


def safe_entries(archive: zipfile.ZipFile, max_total: int) -> dict[str, bytes]:
    require(archive.testzip() is None, "Corrupt ZIP archive")
    files: dict[str, bytes] = {}
    total = 0
    for entry in archive.infolist():
        name = entry.filename
        path = PurePosixPath(name)
        require(
            not path.is_absolute()
            and ".." not in path.parts
            and "\\" not in name
            and not stat.S_ISLNK(entry.external_attr >> 16),
            "Unsafe ZIP path",
        )
        if entry.is_dir():
            continue
        require(name == str(path) and name not in files, "Duplicate or invalid ZIP path")
        total += entry.file_size
        require(total <= max_total, "ZIP archive exceeds the size limit")
        files[name] = archive.read(entry)
    return files


def verify_checksums(files: dict[str, bytes]) -> None:
    require("SHA256SUMS" in files, "Missing SHA256SUMS")
    listed: dict[str, str] = {}
    try:
        lines = files["SHA256SUMS"].decode("utf-8").splitlines()
        for line in lines:
            if not line.strip():
                continue
            expected, name = line.split(maxsplit=1)
            name = name.removeprefix("*").removeprefix("./")
            require(name not in listed, "Duplicate checksum path")
            listed[name] = expected
    except (UnicodeDecodeError, ValueError) as exc:
        raise ValueError("Invalid SHA256SUMS") from exc
    actual = {name: sha256(data) for name, data in files.items() if name != "SHA256SUMS"}
    require(listed == actual, "SHA256SUMS mismatch")


def verify_original(path: Path) -> bytes:
    data = read_limited(path, SPEC["archive_bytes"])
    require(len(data) == SPEC["archive_bytes"], "Unexpected source ZIP size")
    require(sha256(data) == SOURCE_ARCHIVE_SHA256, "Source ZIP SHA-256 mismatch")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            files = safe_entries(archive, MAX_CHECKPOINT_BYTES)
    except zipfile.BadZipFile as exc:
        raise ValueError("Invalid source ZIP") from exc
    verify_checksums(files)
    progress = json.loads(files["progress.json"])
    require(
        progress.get("target") == SPEC["progress"]["target"]
        and progress.get("completed") == SPEC["progress"]["completed"]
        and progress.get("remaining") == SPEC["progress"]["remaining"],
        "Source ZIP checkpoint does not match the pinned start state",
    )
    return data


def inspect_checkpoint(data: bytes) -> tuple[dict, dict, dict, dict]:
    require(len(data) <= MAX_BUNDLE_BYTES, "Unexpected checkpoint ZIP size")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            files = safe_entries(archive, MAX_CHECKPOINT_BYTES)
    except zipfile.BadZipFile as exc:
        raise ValueError("Invalid checkpoint ZIP") from exc
    verify_checksums(files)
    required = {"progress.json", "results/summary.json", "results/random_baselines.json", "results/verification.json"}
    require(required <= files.keys(), "Checkpoint ZIP is missing required result files")
    progress = json.loads(files["progress.json"])
    summary = json.loads(files["results/summary.json"])
    baselines = json.loads(files["results/random_baselines.json"])
    verification = json.loads(files["results/verification.json"])
    target = SPEC["progress"]["target"]
    rows = sum(name.startswith("core_live/run/rows/") and name.endswith(".json") for name in files)
    require(
        progress.get("target") == target
        and isinstance(progress.get("completed"), int)
        and 0 <= progress["completed"] <= target
        and progress.get("remaining") == target - progress["completed"]
        and rows == progress["completed"],
        "Checkpoint progress and row counts disagree",
    )
    require(progress.get("prior_off") == SPEC["progress"]["prior_off"], "Inherited rows changed")
    require(progress.get("core_only") == progress["completed"] - SPEC["progress"]["prior_off"], "Core-only row count disagrees")
    require(
        summary.get("completed") == progress["completed"]
        and summary.get("target") == target
        and summary.get("scored_prefix") == progress.get("scored_prefix"),
        "Checkpoint summary and progress disagree",
    )
    require(progress.get("overall") == summary.get("overall"), "Checkpoint score and progress disagree")
    require(progress.get("random_baselines") == baselines.get("overall"), "Checkpoint baselines and progress disagree")
    require(len(summary.get("categories", [])) == 14, "Checkpoint category count disagrees")
    require(
        verification.get("rows") == summary.get("scored_prefix")
        and verification.get("categories") == 14
        and verification.get("outcome") == "matched",
        "Checkpoint verification record is invalid",
    )
    return progress, summary, baselines, verification


def secret_key() -> bytes:
    value = os.environ.get("MMLU_CORE_AES_KEY", "")
    try:
        key = bytes.fromhex(value)
    except ValueError as exc:
        raise ValueError("MMLU_CORE_AES_KEY must be 64 hexadecimal characters") from exc
    require(len(key) == 32, "MMLU_CORE_AES_KEY must be 32 bytes")
    return key


def mac_key(key: bytes) -> bytes:
    return hmac.new(key, b"nano-dora:mmlu-core-state:mac:v1", hashlib.sha256).digest()


def encrypt(plaintext: bytes) -> bytes:
    key = secret_key()
    iv = secrets.token_bytes(16)
    result = subprocess.run(
        ["openssl", "enc", "-aes-256-cbc", "-e", "-K", key.hex(), "-iv", iv.hex(), "-nosalt"],
        input=plaintext,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    tag = hmac.new(mac_key(key), MAGIC + iv + result.stdout, hashlib.sha256).digest()
    return MAGIC + iv + tag + result.stdout


def decrypt(envelope: bytes) -> bytes:
    key = secret_key()
    header_size = len(MAGIC) + 16 + hashlib.sha256().digest_size
    require(len(envelope) > header_size and envelope.startswith(MAGIC), "Unsupported encrypted state format")
    iv_start = len(MAGIC)
    iv = envelope[iv_start:iv_start + 16]
    tag = envelope[iv_start + 16:header_size]
    ciphertext = envelope[header_size:]
    expected = hmac.new(mac_key(key), MAGIC + iv + ciphertext, hashlib.sha256).digest()
    require(hmac.compare_digest(tag, expected), "Encrypted state authentication failed")
    result = subprocess.run(
        ["openssl", "enc", "-aes-256-cbc", "-d", "-K", key.hex(), "-iv", iv.hex(), "-nosalt"],
        input=ciphertext,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return result.stdout


def make_bundle(source: bytes, checkpoint: bytes) -> bytes:
    inspect_checkpoint(checkpoint)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_STORED) as archive:
        archive.writestr(SOURCE_NAME, source)
        archive.writestr(CHECKPOINT_NAME, checkpoint)
    return buffer.getvalue()


def open_bundle(data: bytes) -> tuple[bytes, bytes]:
    require(len(data) <= MAX_BUNDLE_BYTES, "Decrypted bundle exceeds the size limit")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            files = safe_entries(archive, MAX_BUNDLE_BYTES)
    except zipfile.BadZipFile as exc:
        raise ValueError("Invalid decrypted bundle") from exc
    require(set(files) == {SOURCE_NAME, CHECKPOINT_NAME}, "Unexpected files in decrypted bundle")
    require(sha256(files[SOURCE_NAME]) == SOURCE_ARCHIVE_SHA256, "Source ZIP SHA-256 mismatch")
    inspect_checkpoint(files[CHECKPOINT_NAME])
    return files[SOURCE_NAME], files[CHECKPOINT_NAME]


def atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    except BaseException:
        Path(name).unlink(missing_ok=True)
        raise


def encrypt_bundle(args: argparse.Namespace) -> None:
    source = verify_original(args.source_zip)
    checkpoint = read_limited(args.checkpoint_zip, MAX_BUNDLE_BYTES)
    output = encrypt(make_bundle(source, checkpoint))
    atomic_write(args.output, output)
    print(json.dumps({"encrypted_bytes": len(output), "sha256": sha256(output)}))


def decrypt_bundle(args: argparse.Namespace) -> None:
    envelope = read_limited(args.input, MAX_BUNDLE_BYTES)
    source, checkpoint = open_bundle(decrypt(envelope))
    args.out_dir.mkdir(parents=True, exist_ok=True)
    require(not any(args.out_dir.iterdir()), "Output directory must be empty")
    atomic_write(args.out_dir / SOURCE_NAME, source)
    atomic_write(args.out_dir / CHECKPOINT_NAME, checkpoint)
    progress, _, _, _ = inspect_checkpoint(checkpoint)
    print(json.dumps({"state": progress.get("state"), "completed": progress["completed"], "target": progress["target"]}))


def restore_workspace(args: argparse.Namespace) -> None:
    source = verify_original(args.source_zip)
    checkpoint = read_limited(args.checkpoint_zip, MAX_BUNDLE_BYTES)
    progress, _, _, _ = inspect_checkpoint(checkpoint)
    with zipfile.ZipFile(io.BytesIO(checkpoint)) as archive:
        files = safe_entries(archive, MAX_CHECKPOINT_BYTES)
    verify_checksums(files)
    args.work_dir.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        target = args.work_dir.joinpath(*PurePosixPath(name).parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    marker = args.work_dir / ".imported-archive.sha256"
    marker.write_text(sha256(source), encoding="ascii")
    print(json.dumps({"state": progress.get("state"), "completed": progress["completed"], "target": progress["target"]}))


def complete_state(progress: dict, summary: dict, verification: dict) -> bool:
    target = SPEC["progress"]["target"]
    return (
        progress.get("state") == "COMPLETE"
        and progress.get("completed") == target
        and summary.get("state") == "COMPLETE"
        and summary.get("completed") == target
        and summary.get("scored_prefix") == target
        and summary.get("overall", {}).get("n") == target
        and summary.get("overall", {}).get("fail") == 0
        and verification.get("outcome") == "matched"
        and verification.get("rows") == target
    )


def validate_checkpoint(args: argparse.Namespace) -> None:
    progress, summary, _, verification = inspect_checkpoint(read_limited(args.checkpoint_zip, MAX_BUNDLE_BYTES))
    complete = complete_state(progress, summary, verification)
    if args.github_output:
        with args.github_output.open("a", encoding="utf-8") as stream:
            stream.write(f"complete={'true' if complete else 'false'}\n")
            stream.write(f"state={progress.get('state', 'UNKNOWN')}\n")
            stream.write(f"completed={progress['completed']}\n")
            stream.write(f"remaining={progress['remaining']}\n")
            stream.write(f"verification={verification.get('outcome', 'UNKNOWN')}\n")
    if args.require_complete:
        require(complete, "MMLU-Pro core-only run is not fully complete and verified")
    print(json.dumps({"complete": complete, "state": progress.get("state"), "completed": progress["completed"], "remaining": progress["remaining"], "verification": verification.get("outcome")}))


def export_report(args: argparse.Namespace) -> None:
    checkpoint = read_limited(args.checkpoint_zip, MAX_BUNDLE_BYTES)
    progress, summary, baselines, verification = inspect_checkpoint(checkpoint)
    complete = complete_state(progress, summary, verification)
    if args.require_complete:
        require(complete, "Refusing to export a final report from an incomplete run")
    verify_fields = ("outcome", "rows", "categories", "sealed_sha256", "test_parquet_sha256", "labels_sha256", "order_sha256")
    report = {
        "schema_version": 1,
        "benchmark": SPEC["benchmark"],
        "split": SPEC["split"],
        "mode": SPEC["mode"],
        "source_archive_sha256": SOURCE_ARCHIVE_SHA256,
        "revisions": SPEC["revisions"],
        "data_sha256": SPEC["data_sha256"],
        "measurement": {
            "as_of_jst": progress.get("as_of_jst"),
            "state": progress.get("state"),
            "complete": complete,
            "target": progress["target"],
            "completed": progress["completed"],
            "remaining": progress["remaining"],
            "scored_prefix": summary.get("scored_prefix"),
            "overall": summary.get("overall"),
            "categories": summary.get("categories"),
            "random_baselines": baselines,
            "verification": {key: verification.get(key) for key in verify_fields},
            "dispatch_limits": progress.get("dispatch_limits", []),
            "workers_max": SPEC["workers_max"],
            "python": SPEC["python"],
        },
        "actions_run": {
            "run_id": os.environ.get("GITHUB_RUN_ID"),
            "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
            "source_commit": os.environ.get("GITHUB_SHA"),
            "runner_os": os.environ.get("RUNNER_OS"),
            "runner_arch": os.environ.get("RUNNER_ARCH"),
        },
    }
    payload = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    atomic_write(args.output, payload)
    print(json.dumps({"complete": complete, "state": progress.get("state"), "completed": progress["completed"], "report_sha256": sha256(payload)}))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    encrypt_parser = commands.add_parser("encrypt-bundle")
    encrypt_parser.add_argument("--source-zip", type=Path, required=True)
    encrypt_parser.add_argument("--checkpoint-zip", type=Path, required=True)
    encrypt_parser.add_argument("--output", type=Path, required=True)
    encrypt_parser.set_defaults(func=encrypt_bundle)

    decrypt_parser = commands.add_parser("decrypt-bundle")
    decrypt_parser.add_argument("--input", type=Path, required=True)
    decrypt_parser.add_argument("--out-dir", type=Path, required=True)
    decrypt_parser.set_defaults(func=decrypt_bundle)

    restore_parser = commands.add_parser("restore-workspace")
    restore_parser.add_argument("--source-zip", type=Path, required=True)
    restore_parser.add_argument("--checkpoint-zip", type=Path, required=True)
    restore_parser.add_argument("--work-dir", type=Path, required=True)
    restore_parser.set_defaults(func=restore_workspace)

    validate_parser = commands.add_parser("validate-checkpoint")
    validate_parser.add_argument("--checkpoint-zip", type=Path, required=True)
    validate_parser.add_argument("--github-output", type=Path)
    validate_parser.add_argument("--require-complete", action="store_true")
    validate_parser.set_defaults(func=validate_checkpoint)

    report_parser = commands.add_parser("export-report")
    report_parser.add_argument("--checkpoint-zip", type=Path, required=True)
    report_parser.add_argument("--output", type=Path, required=True)
    report_parser.add_argument("--require-complete", action="store_true")
    report_parser.set_defaults(func=export_report)
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()
    try:
        args.func(args)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, json.JSONDecodeError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"state operation failed: {exc}") from exc
