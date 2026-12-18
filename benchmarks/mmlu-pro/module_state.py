"""Encrypt and authenticate per-question MMLU-Pro module predictions."""

from __future__ import annotations

import argparse
import hashlib
import hmac
import io
import json
from pathlib import Path
import secrets
import subprocess
import zipfile

from actions_state import atomic_write, safe_entries, secret_key


MAGIC = b"NANO-DORA-MMLU-MODULE\x01"
MAX_BYTES = 64 * 1024 * 1024
ROW_FIELDS = {
    "id", "n", "input_sha256", "off_status", "off_choice", "on_status", "on_choice",
    "module_fired", "module_accepted", "module_name", "module_rule", "module_proof_sha256",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def derive_mac_key(key: bytes) -> bytes:
    return hmac.new(key, b"nano-dora:mmlu-module-predictions:mac:v1", hashlib.sha256).digest()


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
    ciphertext = result.stdout
    tag = hmac.new(derive_mac_key(key), MAGIC + iv + ciphertext, hashlib.sha256).digest()
    return MAGIC + iv + tag + ciphertext


def decrypt(envelope: bytes) -> bytes:
    key = secret_key()
    header_size = len(MAGIC) + 16 + hashlib.sha256().digest_size
    if len(envelope) <= header_size or not envelope.startswith(MAGIC):
        raise ValueError("unsupported MMLU-Pro module artifact format")
    iv_start = len(MAGIC)
    iv = envelope[iv_start:iv_start + 16]
    tag = envelope[iv_start + 16:header_size]
    ciphertext = envelope[header_size:]
    expected = hmac.new(derive_mac_key(key), MAGIC + iv + ciphertext, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, expected):
        raise ValueError("MMLU-Pro module artifact authentication failed")
    result = subprocess.run(
        ["openssl", "enc", "-aes-256-cbc", "-d", "-K", key.hex(), "-iv", iv.hex(), "-nosalt"],
        input=ciphertext,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return result.stdout


def make_payload(predictions: bytes, manifest_bytes: bytes) -> bytes:
    manifest = json.loads(manifest_bytes)
    if manifest.get("predictions_sha256") != sha(predictions):
        raise ValueError("module prediction hash does not match its manifest")
    if manifest.get("gold_available_to_inference") is not False:
        raise ValueError("module artifact manifest does not isolate gold")
    rows = [json.loads(line) for line in predictions.splitlines() if line.strip()]
    if len(rows) != manifest.get("rows") or any(set(row) != ROW_FIELDS for row in rows):
        raise ValueError("module predictions have invalid row shape or count")
    if any("question" in row or "options" in row or "gold_answer" in row for row in rows):
        raise ValueError("module predictions contain protected input data")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("predictions.jsonl", predictions)
        archive.writestr("predictions_manifest.json", manifest_bytes)
    payload = buffer.getvalue()
    if len(payload) > MAX_BYTES:
        raise ValueError("module artifact exceeds size limit")
    return payload


def open_payload(payload: bytes) -> dict[str, bytes]:
    if len(payload) > MAX_BYTES:
        raise ValueError("decrypted module artifact exceeds size limit")
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        files = safe_entries(archive, MAX_BYTES)
    if set(files) != {"predictions.jsonl", "predictions_manifest.json"}:
        raise ValueError("module artifact contains unexpected files")
    manifest = json.loads(files["predictions_manifest.json"])
    predictions = files["predictions.jsonl"]
    if manifest.get("predictions_sha256") != sha(predictions):
        raise ValueError("decrypted module predictions do not match their manifest")
    return files


def encrypt_predictions(args: argparse.Namespace) -> None:
    predictions = args.predictions.read_bytes()
    manifest = args.manifest.read_bytes()
    payload = make_payload(predictions, manifest)
    envelope = encrypt(payload)
    atomic_write(args.output, envelope)
    print(json.dumps({"encrypted_bytes": len(envelope), "sha256": sha(envelope),
                      "rows": json.loads(manifest).get("rows")}))


def decrypt_predictions(args: argparse.Namespace) -> None:
    envelope = args.input.read_bytes()
    if len(envelope) > MAX_BYTES:
        raise ValueError("encrypted module artifact exceeds size limit")
    files = open_payload(decrypt(envelope))
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if any(args.out_dir.iterdir()):
        raise ValueError("decrypted module output directory must be empty")
    for name, content in files.items():
        (args.out_dir / name).write_bytes(content)
    print(json.dumps({"files": sorted(files), "rows": json.loads(files["predictions_manifest.json"]).get("rows")}))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    encrypt_parser = commands.add_parser("encrypt-predictions")
    encrypt_parser.add_argument("--predictions", type=Path, required=True)
    encrypt_parser.add_argument("--manifest", type=Path, required=True)
    encrypt_parser.add_argument("--output", type=Path, required=True)
    encrypt_parser.set_defaults(func=encrypt_predictions)
    decrypt_parser = commands.add_parser("decrypt-predictions")
    decrypt_parser.add_argument("--input", type=Path, required=True)
    decrypt_parser.add_argument("--out-dir", type=Path, required=True)
    decrypt_parser.set_defaults(func=decrypt_predictions)
    return parser


if __name__ == "__main__":
    arguments = build_parser().parse_args()
    arguments.func(arguments)
