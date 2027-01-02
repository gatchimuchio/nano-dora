"""Serialize existing full-cohort CPU measurements; read only run and tree metadata."""
import hashlib
import json
import os
import re
import subprocess
import sys
import time


def fingerprint(ref, scope="core"):
    if ref != "HEAD" and not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("Invalid revision")
    common = ("python/", "pyproject.toml")
    if scope == "gpqa":
        paths = common + ("benchmarks/gpqa/python-live-modules/run_modules_live.py",
                          "benchmarks/gpqa/python-live-modules/live_transport_backoff.py",
                          "benchmarks/gpqa/aggregate_main_partitions.py",
                          ".github/workflows/gpqa-main.yml", ".github/workflows/gpqa-main-segment.yml")
    elif scope == "core":
        paths = common + ("benchmarks/mmlu-pro/", "benchmarks/core-support/",
                          "benchmarks/decision-index/modules/", ".github/workflows/core-support.yml")
    else:
        raise ValueError("Invalid scope")
    raw = subprocess.check_output(["git", "ls-tree", "-r", "-z", ref, "--", *paths])
    records = []
    for record in raw.split(b"\0"):
        if not record:
            continue
        _, path = record.split(b"\t", 1)
        if path.startswith(b"python/") or path == b"pyproject.toml" or scope == "gpqa" or (
            path.startswith(b"benchmarks/mmlu-pro/mmlu_") and path.endswith(b".py") or
            path.startswith(b"benchmarks/core-support/") and path.count(b"/") == 2
            and path.endswith(b".py") and not path.endswith(b"/revision_queue.py") or
            path.startswith(b"benchmarks/decision-index/modules/") and path.endswith(b".py") or
            path == b".github/workflows/core-support.yml"
        ):
            records.append(record)
    if not records:
        raise ValueError("Cannot identify implementation")
    return hashlib.sha256(b"\0".join(records)).hexdigest()


def core_scope(jobs):
    names = {job["name"] for job in jobs if job["name"].startswith("measure (")}
    mmlu = {f"measure (mmlu, 8, {i})" for i in range(8)}
    all_jobs = mmlu | {f"measure (evalsafe, 8, {i})" for i in range(8)} | {
        f"measure (when2call, 4, {i})" for i in range(4)}
    if names == all_jobs:
        return "all"
    if names == mmlu:
        return "mmlu"
    return "unknown"


def eligible(runs, target, identity, coverage=None):
    if any(r["status"] != "completed" for r in runs):
        return False, "A cohort measurement is active or pending"
    for run in runs:
        if identity(run["head_sha"]) != target:
            continue
        if coverage is None or coverage(run) != "mmlu":
            return False, "Implementation already has a full or unresolved measurement attempt"
    return True, "Required full implementation measurement is missing"


def dispatch(workflow, scope="core"):
    payload = {"ref": "main"}
    if scope == "core":
        payload["inputs"] = {"cohort": "all", "live_smoke": False}
    elif scope != "gpqa":
        raise ValueError("Invalid scope")
    subprocess.run(["gh", "api", "--method", "POST", workflow + "/dispatches", "--input", "-"],
                   input=json.dumps(payload), text=True, check=True)


def main(scope="core"):
    repo = os.environ["GITHUB_REPOSITORY"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("Invalid repository identity")
    if scope not in {"core", "gpqa"}:
        raise ValueError("Invalid scope")
    workflow = f"repos/{repo}/actions/workflows/" + ("core-support.yml" if scope == "core" else "gpqa-main.yml")

    def api(path):
        return json.loads(subprocess.check_output(["gh", "api", path], text=True))

    def runs():
        return api(workflow + "/runs?branch=main&per_page=100")["workflow_runs"]

    def coverage(run):
        return core_scope(api(f"repos/{repo}/actions/runs/{run['id']}/jobs?per_page=100")["jobs"])

    def identity(ref):
        return fingerprint(ref, scope)

    def reference_capacity_available():
        # A manually initiated older science cohort must not be displaced by
        # the Main queue. Metadata only; never launch or remeasure that cohort.
        if scope != "gpqa":
            return True
        legacy=f"repos/{repo}/actions/workflows/gpqa-full.yml/runs?branch=main&per_page=100"
        return not any(r["status"]!="completed" for r in api(legacy)["workflow_runs"])

    target = identity("HEAD")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if api(f"repos/{repo}/branches/main")["commit"]["sha"] != head:
        print("Newer push will handle its own revision")
        return
    if not reference_capacity_available():
        print("A previously initiated science cohort is still active")
        return
    current = runs()
    allowed, message = eligible(current, target, identity, coverage if scope == "core" else None)
    print(message, flush=True)
    if not allowed:
        return
    # A second query narrows the race against a manually initiated measurement.
    current = runs()
    allowed, message = eligible(current, target, identity, coverage if scope == "core" else None)
    if not allowed or not reference_capacity_available() or api(f"repos/{repo}/branches/main")["commit"]["sha"] != head:
        print(message if not allowed else "Main changed before dispatch")
        return
    previous_ids = {r["id"] for r in current}
    dispatch(workflow, scope)
    for _ in range(12):
        new = [r for r in runs() if r["id"] not in previous_ids and r["head_sha"] == head
               and r["event"] == "workflow_dispatch"]
        if len(new) == 1:
            print(f"New {scope} full measurement visible: {new[0]['id']} at {head}")
            return
        if len(new) > 1:
            raise RuntimeError("Multiple matching runs appeared; do not dispatch again")
        time.sleep(5)
    raise RuntimeError("Dispatch accepted but not yet visible; do not retry automatically")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) == 2 else "core")
