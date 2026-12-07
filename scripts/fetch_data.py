"""Download the ARQMath-3 Task 2 runs, official qrels and LaTeX formula index into the shared cache.

Usage: python3 scripts/fetch_data.py [cache_dir]
Writes <cache_dir>/SHA256SUMS. Existing files are kept and only hashed.
"""
import hashlib
import os
import sys
import urllib.parse
import urllib.request

BASE = "https://www.cs.rit.edu/~dprl/ARQMath-backup/"
RUN_DIR = "Runs/ARQMath-3/Task 2/"
RUNS = [
    "Baseline-task2-TangentS-auto-math-p.tsv",
    "DPRL-Task2-CFT-auto-math-A.tsv",
    "DPRL-Task2-CFTED-auto-math-P.tsv",
    "DPRL-Task2-LTR-auto-math-A.tsv",
    "DPRL-Task2-MathAMR-auto-both-A.tsv",
    "DPRL-Task2-RRAMRCFTED-auto-both-A.tsv",
    "JU_NITS-task2-formulaL-auto-formula-P.tsv",
    "JU_NITS-task2-formulaO-auto-formula-A.tsv",
    "JU_NITS-task2-formulaS-auto-formula-A.tsv",
    "MathDowsers-task2-L8-auto-math-P.tsv",
    "MathDowsers-task2-latex_L8_a035-auto-math-A.tsv",
    "MathDowsers-task2-latex_L8_a040-auto-math-A.tsv",
    "XYPhoc-task2-xy5-auto-math-a-2022.tsv",
    "XYPhoc-task2-xy5IDF-auto-math-a-2022.tsv",
    "XYPhoc-task2-xy7o4-auto-math-a-2022.tsv",
    "approach0-task2-a0-manual-math-A.tsv",
    "approach0-task2-fusion02_ctx-auto-both-A.tsv",
    "approach0-task2-fusion_alpha02-manual-both-A.tsv",
    "approach0-task2-fusion_alpha03-manual-both-A.tsv",
    "approach0-task2-fusion_alpha05-manual-both-P.tsv",
]
FILES = [(RUN_DIR + r, "runs/" + r) for r in RUNS] + [
    ("Evaluation/ Scripts & Qrels/ARQMath-3/Task2/Qrel Files/qrel_task2_2022_official.tsv", "qrel_task2_2022_official.tsv"),
    ("Formulas/latex_representation_v3.zip", "latex_representation_v3.zip"),
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def main():
    cache = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "..", "cache", "datasets", "arqmath3-task2")
    os.makedirs(os.path.join(cache, "runs"), exist_ok=True)
    lines = []
    for remote, local in FILES:
        dest = os.path.join(cache, local)
        if not os.path.exists(dest):
            url = BASE + urllib.parse.quote(remote)
            tmp = dest + ".part"
            with urllib.request.urlopen(url, timeout=120) as resp, open(tmp, "wb") as out:
                while block := resp.read(1 << 20):
                    out.write(block)
            os.replace(tmp, dest)
        lines.append(f"{sha256(dest)}  {local}")
        print(lines[-1], flush=True)
    with open(os.path.join(cache, "SHA256SUMS"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
