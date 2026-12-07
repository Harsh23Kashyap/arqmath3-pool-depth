"""Second development-slice power check, for the revised endpoint (share S instead of the raw gap).

The first check (results/dev/dev_power.json) showed the raw gap g = nDCG' - nDCG0 scales with run quality:
a run with nothing relevant has g = 0 whatever its pool depth. The share S removes that scale.
Usage: python3 scripts/dev_power_check_v2.py <data_dir> <out_dir> [out_name] [--all-teams]
The v2 record (dev_power_v2.json) used all four teams with an eligible alternate, which --all-teams reproduces;
the v3 record (dev_power_v3.json) uses the default P-file rule in src/endpoint.py.
"""
import gzip
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import arqmath_eval as ae  # noqa: E402
import endpoint as ep  # noqa: E402
import split  # noqa: E402
from prt.integrity import open_new, sha256_file  # noqa: E402

HALF_WIDTH = 0.02


def main():
    data, out = sys.argv[1], sys.argv[2]
    out_name = sys.argv[3] if len(sys.argv) > 3 else "dev_power_v2.json"
    all_teams = "--all-teams" in sys.argv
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
    teams = ep.eligible_teams(require_p_file=not all_teams)
    runs = sorted({r for s in teams.values() for r in [s["primary"]] + s["alternates"]})
    lists = {}
    for r in runs:
        full, prime, _ = ae.build_lists(ae.read_run(os.path.join(data, "runs", r)), vmap, qrels)
        lists[r] = (full, prime)
    tables = ep.per_topic_tables(lists, qrels, dev)
    d, per_team = ep.endpoint(tables, teams, dev)
    mech = ep.mechanism(tables, teams, dev)
    boot = ep.bootstrap(tables, teams, dev, 2000, 7)
    se_dev = boot["D_se"]
    # SE shrinks with the square root of the topic count
    n_endpoint = math.ceil(len(dev) * (1.96 * se_dev / HALF_WIDTH) ** 2)
    record = {
        "n_dev": len(dev), "teams": list(teams),
        "D_dev": round(d, 4), "D_dev_se": round(se_dev, 4), "D_dev_ci": [round(x, 4) for x in boot["D_ci"]],
        "per_team_delta_share": {k: round(v, 4) for k, v in per_team.items()},
        "mechanism_dev": {"dJ_16_25": round(mech[0], 4), "dJ_26_50": round(mech[1], 4), "contrast": round(mech[2], 4)},
        "per_run_judged_16_25": {r: round(ep.mean_judged(tables[r][2], dev), 3) for r in runs},
        "per_run_share": {r: round(ep.share(tables[r][0], tables[r][1], dev), 4) for r in runs},
        "precision_half_width": HALF_WIDTH, "topics_needed_endpoint": n_endpoint,
    }
    with open_new(os.path.join(out, out_name)) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
