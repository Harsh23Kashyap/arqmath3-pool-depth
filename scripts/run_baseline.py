"""Baseline fidelity: re-score 3 released runs on all 76 topics and compare with Table 4.

Also writes the formula-to-visual-id map for the formula ids of all 20 runs to <pkg>/cache/ so the
development-slice power check does not stream the index twice.
Usage: python3 scripts/run_baseline.py <data_dir> <out_dir>
"""
import csv
import gzip
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import arqmath_eval as ae  # noqa: E402
from prt.integrity import open_new, sha256_file  # noqa: E402

REPORTED = {
    "Tangent-S": (0.540, 0.336, 0.511),
    "fusion_alph05": (0.720, 0.568, 0.688),
    "TangentCFT2ED": (0.694, 0.480, 0.611),
}
TOL = 0.001


def main():
    data, out = sys.argv[1], sys.argv[2]
    runs_dir = os.path.join(data, "runs")
    all_runs = sorted(os.listdir(runs_dir))
    qrels = ae.read_qrels(os.path.join(data, "qrel_task2_2022_official.tsv"))
    t0 = time.time()
    needed = ae.run_formula_ids([os.path.join(runs_dir, r) for r in all_runs])
    vmap, conflicts = ae.load_visual_map(os.path.join(data, "latex_representation_v3.zip"), needed)
    t_map = time.time() - t0
    os.makedirs(os.path.join(PKG, "cache"), exist_ok=True)
    map_path = os.path.join(PKG, "cache", "visual_map_20runs.tsv.gz")
    with open_new(map_path, "xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
        for fid in sorted(vmap):
            gz.write(f"{fid}\t{vmap[fid]}\n".encode())

    rows, ok = [], True
    for name, (r_nd, r_map, r_p10) in REPORTED.items():
        run = ae.read_run(os.path.join(runs_dir, ae.TABLE4_ROWS[name]))
        _, prime, missing = ae.build_lists(run, vmap, qrels)
        m = ae.prime_measures(qrels, prime)
        diffs = [m["ndcg_prime"] - r_nd, m["map_prime"] - r_map, m["p10_prime"] - r_p10]
        within = all(abs(d) <= TOL for d in diffs)
        ok &= within
        rows.append({"row": name, "file": ae.TABLE4_ROWS[name], "reported": [r_nd, r_map, r_p10],
                     "ours": [round(m["ndcg_prime"], 6), round(m["map_prime"], 6), round(m["p10_prime"], 6)],
                     "diff": [round(d, 6) for d in diffs], "within_tolerance": within,
                     "topics_scored": m["topics"], "formula_ids_missing_from_index": missing})
    order = sorted(rows, key=lambda r: -r["ours"][0])
    order_ok = [r["row"] for r in order] == ["fusion_alph05", "TangentCFT2ED", "Tangent-S"]
    record = {
        "evidence": "released-output replay",
        "tolerance_abs": TOL,
        "rows": rows,
        "ordering_matches": order_ok,
        "all_within_tolerance": ok,
        "formula_ids_needed_20_runs": len(needed),
        "formula_ids_mapped": len(vmap),
        "visual_id_conflicts_across_index_files": conflicts,
        "map_seconds": round(t_map, 1),
        "visual_map": {"path": "cache/visual_map_20runs.tsv.gz", "sha256": sha256_file(map_path)},
        "qrels_topics": len(qrels),
    }
    with open_new(os.path.join(out, "baseline.json")) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    with open_new(os.path.join(out, "baseline_table.tsv"), "x", ) as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["row", "file", "nDCG_reported", "nDCG_ours", "MAP_reported", "MAP_ours", "P10_reported", "P10_ours"])
        for r in rows:
            w.writerow([r["row"], r["file"], r["reported"][0], r["ours"][0], r["reported"][1], r["ours"][1], r["reported"][2], r["ours"][2]])
    print(json.dumps({k: record[k] for k in ("all_within_tolerance", "ordering_matches", "formula_ids_needed_20_runs",
                                              "formula_ids_mapped", "visual_id_conflicts_across_index_files", "map_seconds")}))
    for r in rows:
        print(r["row"], "reported", r["reported"], "ours", r["ours"], "within", r["within_tolerance"])


if __name__ == "__main__":
    main()
