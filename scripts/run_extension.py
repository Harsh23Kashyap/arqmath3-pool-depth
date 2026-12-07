"""Sealed extension run: pool depth and the share of nDCG' that comes from dropping unjudged formulae.

Usage: python3 scripts/run_extension.py <data_dir> <run_name>
Writes results/extension/<run_name>/ and refuses to start if the seal is broken, the inputs differ from
environment/inputs.sha256, or the output directory already exists.
"""
import json
import os
import random
import statistics as st
import sys
import time

from scipy.stats import kendalltau

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import arqmath_eval as ae  # noqa: E402
import endpoint as ep  # noqa: E402
import split  # noqa: E402
from prt.integrity import append_progress, check_seal, open_new, sha256_file  # noqa: E402

N_BOOT = 10000
SEED = 20261202
MECH_THRESHOLD = 0.10
DISCORDANT_FLOOR = 10
TABLE4 = {
    "Tangent-S": (0.540, 0.336, 0.511), "fusion_alph05": (0.720, 0.568, 0.688), "fusion_alph03": (0.720, 0.565, 0.665),
    "fusion_alph02": (0.715, 0.558, 0.659), "a0": (0.639, 0.501, 0.615), "fusion02_ctx": (0.631, 0.490, 0.611),
    "TangentCFT2ED": (0.694, 0.480, 0.611), "TangentCFT2": (0.641, 0.419, 0.534), "T-CFT2TED+MathAMR": (0.640, 0.388, 0.478),
    "LTR": (0.575, 0.377, 0.566), "MathAMR": (0.316, 0.160, 0.253), "latex_L8_a040": (0.640, 0.451, 0.549),
    "latex_L8_a035": (0.640, 0.450, 0.549), "L8": (0.633, 0.445, 0.549), "xy7o4": (0.472, 0.309, 0.563),
    "xy5": (0.369, 0.211, 0.518), "xy5IDF": (0.322, 0.180, 0.461), "formulaL": (0.161, 0.059, 0.125),
    "formulaO": (0.016, 0.008, 0.001), "formulaS": (0.000, 0.000, 0.000),
}


def check_ready(pkg, data, out_dir):
    """Problems that block the run; empty when it may start."""
    freeze = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(freeze):
        return ["no seal: results/freeze.json is missing"]
    problems = check_seal(pkg)
    if os.path.exists(out_dir):
        problems.append(f"output exists, refusing to overwrite: {os.path.relpath(out_dir, pkg)}")
    with open(os.path.join(pkg, "environment", "inputs.sha256")) as f:
        for line in f:
            if line.strip():
                digest, rel = line.rstrip("\n").split("  ", 1)
                path = os.path.join(data, rel)
                if not os.path.exists(path):
                    problems.append(f"input missing: {rel}")
                elif sha256_file(path) != digest:
                    problems.append(f"input changed: {rel}")
    return problems


def paired_ci(a, b, topics, rng_seed):
    rng = random.Random(rng_seed)
    diffs = [a[t] - b[t] for t in topics]
    boots = sorted(st.mean(rng.choice(diffs) for _ in diffs) for _ in range(N_BOOT))
    return st.mean(diffs), (boots[int(0.025 * N_BOOT)], boots[int(0.975 * N_BOOT) - 1])


def main():
    data, name = sys.argv[1], sys.argv[2]
    out = os.path.join(PKG, "results", "extension", name)
    problems = check_ready(PKG, data, out)
    if problems:
        raise SystemExit("refusing to run:\n" + "\n".join(problems))
    os.makedirs(out)
    progress = os.path.join(out, "progress.jsonl")
    t0 = time.time()
    append_progress(progress, {"step": "start", "t": 0})

    qrels = ae.read_qrels(os.path.join(data, "qrel_task2_2022_official.tsv"))
    cohort = split.cohort_topics(qrels)
    all_runs = sorted(ae.TABLE4_ROWS.values())
    paths = {r: os.path.join(data, "runs", r) for r in all_runs}
    vmap, conflicts = ae.load_visual_map(os.path.join(data, "latex_representation_v3.zip"), ae.run_formula_ids(paths.values()))
    append_progress(progress, {"step": "visual_map", "ids": len(vmap), "conflicts": conflicts, "t": round(time.time() - t0, 1)})

    lists, missing = {}, {}
    for r in all_runs:
        full, prime, miss = ae.build_lists(ae.read_run(paths[r]), vmap, qrels)
        lists[r], missing[r] = (full, prime), miss
    tables = ep.per_topic_tables(lists, qrels, cohort)
    append_progress(progress, {"step": "tables", "t": round(time.time() - t0, 1)})

    teams = ep.eligible_teams()
    d, per_team = ep.endpoint(tables, teams, cohort)
    boot = ep.bootstrap(tables, teams, cohort, N_BOOT, SEED)
    mech = ep.mechanism(tables, teams, cohort)
    teams4 = ep.eligible_teams(require_p_file=False)
    d4, per_team4 = ep.endpoint(tables, teams4, cohort)
    boot4 = ep.bootstrap(tables, teams4, cohort, N_BOOT, SEED)
    append_progress(progress, {"step": "endpoint", "t": round(time.time() - t0, 1)})

    discordant = sum(1 for t in cohort if any(
        abs(st.mean(tables[a][0][t] - tables[a][1][t] for a in s["alternates"]) - (tables[s["primary"]][0][t] - tables[s["primary"]][1][t])) > 1e-12
        for s in teams.values()))

    table4 = {}
    for row, fname in ae.TABLE4_ROWS.items():
        m = ae.prime_measures(qrels, lists[fname][1])
        ours = (m["ndcg_prime"], m["map_prime"], m["p10_prime"])
        table4[row] = {"file": fname, "reported": TABLE4[row], "ours": [round(x, 6) for x in ours],
                       "within_0.001": all(abs(o - r) <= 0.001 for o, r in zip(ours, TABLE4[row])),
                       "topics": m["topics"], "missing_formula_ids": missing[fname]}

    nd_p = {r: tables[r][0] for r in all_runs}
    order = {}
    for a, b in (("fusion_alph05", "TangentCFT2ED"), ("TangentCFT2ED", "Tangent-S")):
        m_d, ci = paired_ci(nd_p[ae.TABLE4_ROWS[a]], nd_p[ae.TABLE4_ROWS[b]], cohort, SEED)
        order[f"{a} > {b}"] = {"mean_diff": round(m_d, 4), "ci95": [round(x, 4) for x in ci]}
    mean_p = [st.mean(tables[r][0][t] for t in cohort) for r in all_runs]
    mean_0 = [st.mean(tables[r][1][t] for t in cohort) for r in all_runs]
    tau = kendalltau(mean_p, mean_0)

    record = {
        "evidence": "actual local execution",
        "cohort_topics": cohort, "n_cohort": len(cohort), "teams": list(teams), "n_boot": N_BOOT, "seed": SEED,
        "primary": {"D": round(d, 4), "ci95": [round(x, 4) for x in boot["D_ci"]], "se": round(boot["D_se"], 4),
                    "per_team": {k: round(v, 4) for k, v in per_team.items()},
                    "call": ep.verdict(d, boot["D_ci"]) if discordant >= DISCORDANT_FLOOR else "inconclusive (discordant floor not met)",
                    "discordant_topics": discordant, "discordant_floor_met": discordant >= DISCORDANT_FLOOR},
        "mechanism": {"dJ_16_25": round(mech[0], 4), "dJ_26_50": round(mech[1], 4), "contrast": round(mech[2], 4),
                      "contrast_ci95": [round(x, 4) for x in boot["mech_ci"]],
                      "pool_depth_signature": boot["mech_ci"][0] > MECH_THRESHOLD},
        "secondary": {
            "earlier_rule_call": ep.verdict_v2_rule(d, boot["D_ci"]),
            "with_xyphoc": {"D": round(d4, 4), "ci95": [round(x, 4) for x in boot4["D_ci"]],
                            "per_team": {k: round(v, 4) for k, v in per_team4.items()}},
            "per_run_share": {r: round(ep.share(tables[r][0], tables[r][1], cohort), 4) for r in all_runs},
            "per_run_judged_16_25": {r: round(ep.mean_judged(tables[r][2], cohort), 4) for r in all_runs},
            "per_run_judged_26_50": {r: round(ep.mean_judged(tables[r][3], cohort), 4) for r in all_runs},
            "paper_ordering_on_cohort": order,
            "kendall_tau_ndcg_prime_vs_ndcg0": {"tau": round(tau.statistic, 4), "p": float(tau.pvalue)},
            "table4_all_76_topics": table4,
            "table4_within_0.001": sum(v["within_0.001"] for v in table4.values()),
        },
        "visual_id_conflicts": conflicts,
        "seconds": round(time.time() - t0, 1),
    }
    with open_new(os.path.join(out, "extension.json")) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    append_progress(progress, {"step": "done", "t": record["seconds"]})
    print(json.dumps({"primary": record["primary"], "mechanism": record["mechanism"]}, indent=1))


if __name__ == "__main__":
    main()
