"""Fetch the exact pinned public Decision Index cohorts."""
import json, os, urllib.request
from pathlib import Path
root=Path(os.environ["NANO_DORA_DI_ROOT"])/"source/evalsafe-onet"
repo="typesafeAI/evalsafe-onet"
rev="bda14bdd85be4d93140a842332359f526543b314"
url=f"https://huggingface.co/api/datasets/{repo}/revision/{rev}"
with urllib.request.urlopen(url,timeout=60) as response:
    data=json.load(response)
assert data["sha"]==rev
files=[x["rfilename"] for x in data["siblings"]]
for name in ("cases.parquet","questions.parquet"):
    hits=[x for x in files if x.rsplit("/",1)[-1]==name]
    if not hits:
        stem=name.removesuffix(".parquet")
        hits=[x for x in files if x.endswith(".parquet") and stem in x.split("/")[:-1]]
    if len(hits)!=1:
        raise SystemExit(f"could not identify exact single source for {name}")
    with urllib.request.urlopen(f"https://huggingface.co/datasets/{repo}/resolve/{rev}/{hits[0]}", timeout=120) as r:
        (root/name).write_bytes(r.read())
repo="nvidia/When2Call"
rev="0582f7749df63a96fdc3070932e83e72396ace53"
root=Path(os.environ["NANO_DORA_DI_ROOT"])/"source/when2call"
root.mkdir(parents=True)
url=f"https://huggingface.co/api/datasets/{repo}/revision/{rev}"
with urllib.request.urlopen(url,timeout=60) as response:
    data=json.load(response)
assert data["sha"]==rev
files=[x["rfilename"] for x in data["siblings"] if x["rfilename"].rsplit("/",1)[-1]=="when2call_test_mcq.jsonl"]
assert len(files)==1
with urllib.request.urlopen(f"https://huggingface.co/datasets/{repo}/resolve/{rev}/{files[0]}", timeout=120) as r:
    (root/"when2call_test_mcq.jsonl").write_bytes(r.read())

from prepare_public import build_evalsafe, build_when2call, fetch_methodology
p = build_evalsafe()
old = json.loads(Path("benchmarks/capability-progress-20261219.json").read_bytes())
assert p["reproducible_public_agreement_rows"] == 6611
assert p["input_sha256"] == old["evalsafe"]["input_sha256"]
assert p["target_sha256"] == old["evalsafe"]["targets_sha256"]
_, ids, meta = fetch_methodology()
w = build_when2call(set(ids), meta)
assert w["retained_rows"] == 3423
assert w["input_sha256"] == old["when2call"]["input_sha256"]
assert w["target_sha256"] == old["when2call"]["targets_sha256"]
