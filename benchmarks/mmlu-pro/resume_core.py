"""Resume the sealed MMLU-Pro core run on Linux/WSL. See README.md."""

import argparse
import hashlib
import json
import os
import platform
import signal
import stat
import subprocess
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

SPEC = json.loads(Path(__file__).with_name("checkpoint.json").read_text("utf-8"))
ROWS = "core_live/run/rows/"
REQUIRED = {
    "progress.json", "env.sh", "prepare.py", "core_live/run/manifest.json",
    "core_live/bootstrap.sh", "core_live/continue.sh", "core_live/checkpoint.py",
    "core_live/score_core.py", "core_live/random_baseline.py",
}
MARKER = ".imported-archive.sha256"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inspect_zip(archive, *, initial):
    """Check integrity before extraction. The original producer must be trusted."""
    files = {}
    size = 0
    for entry in archive.infolist():
        name = entry.filename
        path = PurePosixPath(name)
        require(not path.is_absolute() and ".." not in path.parts and "\\" not in name
                and not stat.S_ISLNK(entry.external_attr >> 16), f"Unsafe path: {name!r}")
        if entry.is_dir():
            continue
        require(name == str(path) and name not in files and name != MARKER,
                f"Duplicate or invalid path: {name!r}")
        size += entry.file_size
        require(size <= 256 * 1024**2, "Unexpected archive size")
        files[name] = digest(archive.read(entry))

    listed = {}
    for line in archive.read("SHA256SUMS").decode("utf-8").splitlines():
        if line.strip():
            sha, name = line.split(maxsplit=1)
            name = name.removeprefix("*").removeprefix("./")
            require(name not in listed, f"Duplicate checksum: {name}")
            listed[name] = sha
    files.pop("SHA256SUMS")
    require(listed == files, "SHA256SUMS mismatch or incomplete coverage")
    require(REQUIRED <= files.keys(), f"Missing files: {REQUIRED - files.keys()}")
    for name, sha in SPEC["pinned_sha256"].items():
        require(files.get(name) == sha, f"Frozen file mismatch: {name}")

    progress = json.loads(archive.read("progress.json"))
    completed = progress["completed"]
    target = SPEC["progress"]["target"]
    rows = sum(name.startswith(ROWS) and name.endswith(".json") for name in files)
    require(progress["target"] == target and rows == completed <= target
            and progress["remaining"] == target - rows, "Inconsistent row counts")
    if initial:
        for key, value in SPEC["progress"].items():
            require(progress[key] == value, f"Wrong source checkpoint: {key}")
        prefix = SPEC["fixed_prefix"]
        require(progress["overall"]["n"] == prefix["scored"]
                and progress["overall"]["correct"] == prefix["correct"],
                "Wrong source score prefix")
    return progress, files


def full_result(archive):
    progress, _ = inspect_zip(archive, initial=False)
    total = SPEC["progress"]["target"]
    score = progress["overall"]
    verify = json.loads(archive.read("results/verification.json"))
    require(progress["state"] == "COMPLETE" and progress["completed"] == total
            and score["n"] == total and score["fail"] == 0
            and verify["outcome"] == "matched", "Full score has not been verified")
    return score


def restore(archive, work, source_sha, files):
    """Publish the import atomically and never overwrite a newer run."""
    if not work.exists():
        with tempfile.TemporaryDirectory(dir=work.parent) as tmp:
            staged = Path(tmp) / "import"
            archive.extractall(staged)
            (staged / MARKER).write_text(source_sha, encoding="ascii")
            staged.rename(work)
    marker = work / MARKER
    require(marker.is_file() and marker.read_text("ascii") == source_sha,
            "Work directory is from another import. Do not overwrite it.")
    for name, sha in files.items():
        if name.startswith(ROWS) or name.endswith((".py", ".sh")) or name in SPEC["pinned_sha256"]:
            path = work / name
            require(not path.is_symlink() and digest(path.read_bytes()) == sha,
                    f"Imported file changed: {name}")


def snapshot(work):
    subprocess.run(["bash", "-ec", """
        source .venv/bin/activate
        source env.sh
        export PYTHONPATH="$PWD/core_live:$PWD/datasource/packages:$PYTHONPATH"
        exec python core_live/checkpoint.py
    """], cwd=work, check=True)


def run(work):
    prepared = work / ".prepared"
    if not prepared.exists():
        subprocess.run(["bash", "core_live/bootstrap.sh"], cwd=work, check=True)
        prepared.touch()
    job = subprocess.Popen(["bash", "core_live/continue.sh"], cwd=work, start_new_session=True)
    try:
        while True:
            try:
                code = job.wait(timeout=1800)
                break
            except subprocess.TimeoutExpired:
                snapshot(work)
    finally:
        if job.poll() is None:
            os.killpg(job.pid, signal.SIGTERM)
            try:
                job.wait(timeout=60)
            except subprocess.TimeoutExpired:
                os.killpg(job.pid, signal.SIGKILL)
                job.wait()
        snapshot(work)
    if code:
        raise SystemExit(code)
    with zipfile.ZipFile(work / SPEC["source_archive"]) as result:
        print("COMPLETE", json.dumps(full_result(result), ensure_ascii=False))


def interrupt(signum, frame):
    raise KeyboardInterrupt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Trusted original ZIP, kept outside the run")
    parser.add_argument("--work-dir", type=Path, default=Path.home() / "nano-dora-runs/mmlu-pro-core")
    parser.add_argument("--check-only", action="store_true", help="Inspect the original without running it")
    args = parser.parse_args()
    source = args.archive.expanduser().resolve(strict=True)
    work = args.work_dir.expanduser().resolve()
    require(source.stat().st_size == SPEC["archive_bytes"], "Expected the original 1,878-row ZIP")
    with zipfile.ZipFile(source) as archive:
        progress, files = inspect_zip(archive, initial=True)
        print("Source rows:", progress["completed"], "of", progress["target"], flush=True)
        if args.check_only:
            return
        require(platform.system() == "Linux" and platform.python_version() == SPEC["python"],
                "Use Linux/WSL and Python " + SPEC["python"])
        require(not source.is_relative_to(work), "Keep the source ZIP outside the work directory")
        import fcntl
        work.parent.mkdir(parents=True, exist_ok=True)
        lock = (work.parent / ("." + work.name + ".lock")).open("a")
        with lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            restore(archive, work, digest(source.read_bytes()), files)
            signal.signal(signal.SIGTERM, interrupt)
            print("Run directory:", work, flush=True)
            run(work)


if __name__ == "__main__":
    main()
