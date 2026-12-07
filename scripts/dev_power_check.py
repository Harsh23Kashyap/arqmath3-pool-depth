"""Discriminating-power check on the development slice (19 of 76 topics), run before the seal.

Usage: python3 scripts/dev_power_check.py <data_dir> <out_dir>
"""
import gzip
import json
import math
import os
import statistics as st
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import arqmath_eval as ae  # noqa: E402
import split  # noqa: E402
from prt.integrity import open_new, sha256_file  # noqa: E402

HALF_WIDTH = 0.01


def n_for(sd, h):
    return math.ceil((1.96 * sd / h) ** 2) if sd > 0 else 1


def main():
    data, out = sys.argv[1], sys.argv[2]
    base = json.load(open(os.path.join(PKG, "results", "baseline", "baseline.json")))
    map_path = os.path.join(PKG, base["visual_map"]["path"])
    assert sha256_file(map_path) == base["visual_map"]["sha256"], "visual map changed since the baseline"
    vmap = {}
    with gzip.open(map_path, "rt") as f:
        for line in f:
            fid, vid = line.rstrip("\n").split("\t")
            vmap[int(fid)] = vid
    qrels = ae.read_qrels(os.path.join(data, "qrel_task2_2022_official.tsv"))
    dev, cohort = split.split_topics(qrels)
    runs_dir = os.path.join(data, "runs")

    per_team, jf = {}, {"primary": {"16_25": [], "26_50": []}, "alternate": {"16_25": [], "26_50": []}}
    for team, spec in ae.TEAMS.items():
        gaps = {}
        for kind, files in (("primary", [spec["primary"]]), ("alternate", spec["alternates"])):
            for fname in files:
                full, prime, _ = ae.build_lists(ae.read_run(os.path.join(runs_dir, fname)), vmap, qrels)
                gaps[fname], _, _ = ae.condensation_gap(qrels, full, prime, dev)
                for lo, hi, key in ((16, 25, "16_25"), (26, 50, "26_50")):
                    vals = [v for v in ae.judged_fraction(full, qrels, dev, lo, hi).values() if v is not None]
                    jf[kind][key].append(st.mean(vals) if vals else None)
        per_team[team] = {t: st.mean(gaps[a][t] for a in spec["alternates"]) - gaps[spec["primary"]][t] for t in dev}
    delta = {t: st.mean(per_team[team][t] for team in ae.TEAMS) for t in dev}
    d_vals = list(delta.values())
    sd = st.stdev(d_vals)

    order_pairs = {}
    nd = {}
    for name in ("fusion_alph05", "TangentCFT2ED", "Tangent-S"):
        full, prime, _ = ae.build_lists(ae.read_run(os.path.join(runs_dir, ae.TABLE4_ROWS[name])), vmap, qrels)
        nd[name] = ae.topic_ndcg(qrels, prime, dev)
    for a, b in (("fusion_alph05", "TangentCFT2ED"), ("TangentCFT2ED", "Tangent-S")):
        diffs = [nd[a][t] - nd[b][t] for t in dev]
        m, s = st.mean(diffs), st.stdev(diffs)
        # topics needed for a 95% interval on the mean paired difference to exclude zero
        order_pairs[f"{a} > {b}"] = {"dev_mean_diff": round(m, 4), "dev_sd": round(s, 4),
                                     "topics_needed": n_for(s, abs(m)) if m else None}

    def mean_or_none(xs):
        xs = [x for x in xs if x is not None]
        return round(st.mean(xs), 4) if xs else None

    record = {
        "dev_topics": dev, "n_dev": len(dev), "n_cohort_available": len(cohort),
        "delta_mean": round(st.mean(d_vals), 4), "delta_sd": round(sd, 4),
        "delta_nonzero_topics": sum(1 for v in d_vals if abs(v) > 1e-12),
        "precision_half_width": HALF_WIDTH, "topics_needed_for_half_width": n_for(sd, HALF_WIDTH),
        "per_team_mean_delta": {k: round(st.mean(v.values()), 4) for k, v in per_team.items()},
        "judged_fraction_mean": {k: {w: mean_or_none(v) for w, v in d.items()} for k, d in jf.items()},
        "paper_ordering_power": order_pairs,
    }
    with open_new(os.path.join(out, "dev_power.json")) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({k: v for k, v in record.items() if k != "dev_topics"}, indent=1))


if __name__ == "__main__":
    main()
