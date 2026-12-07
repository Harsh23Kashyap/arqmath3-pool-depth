"""Primary endpoint: does an alternate run's nDCG' depend more on dropping unjudged formulae than its team's primary run?

S_r(T) = 1 - sum_t nDCG0_r(t) / sum_t nDCG'_r(t), the share of run r's nDCG' over topics T that comes from
removing unjudged visual ids. D = mean over teams of (mean S over the team's alternates - S of its primary).
"""
import random
import statistics as st

import arqmath_eval as ae

# Table 4 nDCG' below 0.05: too little judged material for a share to mean anything (formulaO 0.016, formulaS 0.000).
EXCLUDED_RUNS = {"JU_NITS-task2-formulaO-auto-formula-A.tsv", "JU_NITS-task2-formulaS-auto-formula-A.tsv"}


def eligible_teams(require_p_file=True):
    """Teams with an eligible alternate. Pool depth followed the submitted P/A designation, so by default a team
    counts only if its primary run file carries the "-P" marker (XYPhoc submitted three files marked "a")."""
    teams = {}
    for team, spec in ae.TEAMS.items():
        alts = [a for a in spec["alternates"] if a not in EXCLUDED_RUNS]
        if alts and (spec["primary"].endswith("-P.tsv") or not require_p_file):
            teams[team] = {"primary": spec["primary"], "alternates": alts}
    return teams


def per_topic_tables(lists_by_run, qrels, topics):
    """{run: (nDCG' by topic, nDCG0 by topic, judged fraction 16-25, judged fraction 26-50)}."""
    out = {}
    for run, (full, prime) in lists_by_run.items():
        _, nd_p, nd_0 = ae.condensation_gap(qrels, full, prime, topics)
        out[run] = (nd_p, nd_0, ae.judged_fraction(full, qrels, topics, 16, 25),
                    ae.judged_fraction(full, qrels, topics, 26, 50))
    return out


def share(nd_p, nd_0, topics):
    num = sum(nd_p[t] for t in topics)
    return 1.0 - sum(nd_0[t] for t in topics) / num if num > 0 else float("nan")


def endpoint(tables, teams, topics):
    per_team = {}
    for team, spec in teams.items():
        s_p = share(tables[spec["primary"]][0], tables[spec["primary"]][1], topics)
        s_a = st.mean(share(tables[a][0], tables[a][1], topics) for a in spec["alternates"])
        per_team[team] = s_a - s_p
    return st.mean(per_team.values()), per_team


def mean_judged(table_j, topics):
    vals = [table_j[t] for t in topics if table_j[t] is not None]
    return st.mean(vals) if vals else float("nan")


def mechanism(tables, teams, topics):
    """Team mean of (primary - alternates) judged fraction at ranks 16-25 and 26-50, and their difference."""
    d16, d26 = [], []
    for spec in teams.values():
        p = tables[spec["primary"]]
        d16.append(mean_judged(p[2], topics) - st.mean(mean_judged(tables[a][2], topics) for a in spec["alternates"]))
        d26.append(mean_judged(p[3], topics) - st.mean(mean_judged(tables[a][3], topics) for a in spec["alternates"]))
    return st.mean(d16), st.mean(d26), st.mean(d16) - st.mean(d26)


def bootstrap(tables, teams, topics, n_boot, seed):
    """Percentile bootstrap over topics (the independent unit) for D and the mechanism contrast."""
    rng = random.Random(seed)
    ds, ms = [], []
    for _ in range(n_boot):
        sample = [rng.choice(topics) for _ in topics]
        ds.append(endpoint(tables, teams, sample)[0])
        ms.append(mechanism(tables, teams, sample)[2])
    ds.sort()
    ms.sort()
    lo, hi = int(0.025 * n_boot), int(0.975 * n_boot) - 1
    return {"D_ci": (ds[lo], ds[hi]), "D_se": st.stdev(ds), "mech_ci": (ms[lo], ms[hi])}


def verdict(d, ci, mei=0.05, floor=0.01):
    """Primary call, checked in this order: reversed, tie, supported and material, supported below the MEI, inconclusive."""
    lo, hi = ci
    if hi < 0:
        return "reversed"
    if -floor < lo and hi < floor:
        return "tie"
    if lo > 0:
        return "supported, material" if d >= mei else "supported, below the 0.05 threshold"
    return "inconclusive"


def verdict_v2_rule(d, ci, mei=0.05, tie_margin=0.03):
    """The rule written before the development checks; kept as a secondary call."""
    lo, hi = ci
    if d >= mei and lo > 0:
        return "supported"
    if d <= -mei and hi < 0:
        return "reversed"
    if -tie_margin < lo and hi < tie_margin:
        return "tie"
    return "inconclusive"
