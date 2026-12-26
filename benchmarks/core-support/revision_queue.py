"""Serialize full CPU MMLU runs; never access question or score content."""
import hashlib
import json
import os
import re
import subprocess
import time


def fingerprint(ref):
    if ref != "HEAD" and not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("Invalid revision")
    raw = subprocess.check_output([
        "git", "ls-tree", "-r", "-z", ref, "--", "python/nanodora/",
        "benchmarks/mmlu-pro/", "benchmarks/core-support/", "pyproject.toml",
        ".github/workflows/core-support.yml",
    ])
    # Exclude diagnostics and documentation, which are never inference inputs.
    records = []
    for record in raw.split(b"\0"):
        if not record:
            continue
        _, path = record.split(b"\t", 1)
        if (path.startswith(b"python/nanodora/") or
            path.startswith(b"benchmarks/mmlu-pro/mmlu_") and path.endswith(b".py") or
            path.startswith(b"benchmarks/core-support/") and path.count(b"/") == 2
            and path.endswith(b".py") and not path.endswith(b"/revision_queue.py") or
            path in {b"pyproject.toml", b".github/workflows/core-support.yml"}):
            records.append(record)
    if not records:
        raise ValueError("Cannot identify implementation")
    return hashlib.sha256(b"\0".join(records)).hexdigest()


def eligible(runs, target, identity):
    if any(r["status"] != "completed" for r in runs):
        return False, "A cohort measurement is active or pending"
    if any(identity(r["head_sha"]) == target for r in runs[:1]):
        return False, "Implementation already has a measurement attempt"
    return True, "New implementation ready"


def dispatch(workflow):
    payload={"ref":"main","inputs":{"cohort":"mmlu","live_smoke":False}}
    subprocess.run(["gh","api","--method","POST",workflow+"/dispatches","--input","-"],
                   input=json.dumps(payload),text=True,check=True)


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("Invalid repository identity")
    workflow = f"repos/{repo}/actions/workflows/core-support.yml"

    def api(path):
        return json.loads(subprocess.check_output(["gh", "api", path], text=True))

    def runs():
        return api(workflow + "/runs?branch=main&per_page=100")["workflow_runs"]

    target = fingerprint("HEAD")
    before = runs()
    allowed, message = eligible(before, target, fingerprint)
    print(message, flush=True)
    if not allowed:
        return
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if api(f"repos/{repo}/branches/main")["commit"]["sha"] != head:
        print("Newer push will handle its own revision")
        return
    # A second query narrows the race against manual dispatches.
    current = runs()
    allowed, message = eligible(current, target, fingerprint)
    if not allowed:
        print(message)
        return
    dispatch(workflow)
    previous_ids = {r["id"] for r in current}
    for _ in range(12):
        if any(r["id"] not in previous_ids for r in runs()):
            print("New full MMLU-Pro measurement is visible")
            return
        time.sleep(5)
    raise RuntimeError("Dispatch accepted but not yet visible; do not retry automatically")


if __name__ == "__main__":
    main()
