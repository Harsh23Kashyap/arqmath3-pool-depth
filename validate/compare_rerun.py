"""Compare the sealed run with its clean rerun under the PROTOCOL.md tolerance and write results/rerun.json.

PROTOCOL.md: extension.json must match exactly except the "seconds" field and the progress timings.
Usage: python3 validate/compare_rerun.py <first run name> <rerun name> <out.json>
"""
import gzip
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDED = ("seconds",)


def diff(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            p = f"{path}.{k}" if path else k
            if path == "" and k in EXCLUDED:
                continue
            if k not in a or k not in b:
                out.append(f"{p}: present in only one run")
            else:
                out += diff(a[k], b[k], p)
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{path}: length {len(a)} against {len(b)}"]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in diff(x, y, f"{path}[{i}]")]
    if type(a) is not type(b) or a != b:
        return [f"{path}: {json.dumps(a)} against {json.dumps(b)}"]
    return []


def load(path):
    with open(path) as f:
        return json.load(f)


def progress(path):
    with open(path) as f:
        return [{k: v for k, v in json.loads(line).items() if k != "t"} for line in f if line.strip()]


def receipt(path):
    with gzip.open(path) as f:
        return json.load(f)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    first, second, out = sys.argv[1], sys.argv[2], sys.argv[3]
    ext = os.path.join("results", "extension")
    a_path, b_path = os.path.join(ext, first, "extension.json"), os.path.join(ext, second, "extension.json")
    a, b = load(os.path.join(PKG, a_path)), load(os.path.join(PKG, b_path))
    differences = diff(a, b)
    pa, pb = progress(os.path.join(PKG, ext, first, "progress.jsonl")), progress(os.path.join(PKG, ext, second, "progress.jsonl"))
    differences += [f"progress.jsonl line {i + 1}: {x} against {y}" for i, (x, y) in enumerate(zip(pa, pb)) if x != y]
    if len(pa) != len(pb):
        differences.append(f"progress.jsonl: {len(pa)} lines against {len(pb)}")
    ra, rb = receipt(os.path.join(PKG, ext, f"receipt-{first}.json.gz")), receipt(os.path.join(PKG, ext, f"receipt-{second}.json.gz"))
    for key in ("returncode", "timed_out", "stdout", "stderr"):
        if ra.get(key) != rb.get(key):
            differences.append(f"receipt {key} differs")
    record = {
        "label": "clean rerun",
        "environment": ("same locked environment (environment/.venv from environment/uv.lock, Python 3.13.14), no new build; "
                        "bytecode writes off (python -B and PYTHONDONTWRITEBYTECODE=1) and existing __pycache__ files bypassed "
                        "(PYTHONPYCACHEPREFIX set to a folder that was never created); the runner rebuilds the visual-id map "
                        "from the pinned zip and reads no package cache"),
        "commands": [
            "cd <root>/toolkit && python3 -m prt heavy -- sh -c 'cd <pkg> && PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=\"$PWD/private/no-pycache\" "
            "environment/.venv/bin/python -B scripts/receipt.py results/extension/receipt-run-2.json.gz -- "
            "environment/.venv/bin/python -B scripts/run_extension.py ../../cache/datasets/arqmath3-task2 run-2'",
            "python3 validate/compare_rerun.py run-1 run-2 results/rerun.json",
        ],
        "runs": {first: {"extension.json": sha(os.path.join(PKG, a_path)), "seconds": a.get("seconds"), "receipt_seconds": ra.get("seconds")},
                 second: {"extension.json": sha(os.path.join(PKG, b_path)), "seconds": b.get("seconds"), "receipt_seconds": rb.get("seconds")}},
        "compared": ["extension.json: every field except seconds (primary, mechanism, secondary, cohort_topics, teams, seed, n_boot, visual_id_conflicts, evidence)",
                     "progress.jsonl: every step and its fields except t",
                     "receipt: returncode, timed_out, stdout, stderr"],
        "excluded_fields": ["extension.json seconds", "progress.jsonl t", "receipt seconds"],
        "tolerances": {"all compared fields": "exact (PROTOCOL.md, Rerun tolerance)"},
        "matched": not differences,
        "differences": differences,
    }
    with open(os.path.join(PKG, out), "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({"matched": record["matched"], "differences": differences[:10], "runs": record["runs"]}, indent=1))


if __name__ == "__main__":
    main()
