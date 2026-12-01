"""Research report registry; no production activation or executable model loading."""
import hashlib,json
from pathlib import Path

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")

def register_report(directory:Path, rows:list[dict], report:dict, *, code_revision:str, model_version:str):
    if report.get("status")!="research_only":
        raise ValueError("Only research reports supported")
    if not code_revision or not model_version:
        raise ValueError("Version and revision required")
    dataset_hash=hashlib.sha256(canonical(sorted(rows,key=lambda r:r["ipo_id"]))).hexdigest()
    manifest={"dataset_sha256":dataset_hash,"code_revision":code_revision,"model_version":model_version,"report":report,"activation":"disabled"}
    payload=canonical(manifest)
    identifier=hashlib.sha256(payload).hexdigest()
    directory.mkdir(parents=True,exist_ok=True)
    path=directory/(identifier+".json")
    try:
        with path.open("xb") as f:
            f.write(payload)
    except FileExistsError:
        if path.read_bytes()!=payload:
            raise ValueError("Registry integrity failure")
    return identifier

def read_report(directory:Path, identifier:str):
    if len(identifier)!=64 or any(c not in "0123456789abcdef" for c in identifier):
        raise ValueError("Invalid report identifier")
    payload=(directory/(identifier+".json")).read_bytes()
    if hashlib.sha256(payload).hexdigest()!=identifier:
        raise ValueError("Registry integrity failure")
    return json.loads(payload)
