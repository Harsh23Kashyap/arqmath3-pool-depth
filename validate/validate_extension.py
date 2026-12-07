"""Separately implemented validation of results/extension/run-1/extension.json.

Recomputes every reported number from the released inputs, using PROTOCOL.md and the paper's metric
definitions (nDCG' with raw relevance gains after removing unjudged visual ids; MAP' and P'@10 with
relevance 2 or 3 counted as relevant). Imports nothing from src/ or scripts/.

Usage: python3 validate/validate_extension.py <data_dir> <extension.json> [<out.json>]
Without <out.json> it prints the record and writes nothing.
"""
import copy
import hashlib
import json
import math
import os
import random
import sys
import zipfile

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED, N_BOOT, FLOOR, MECH_MIN = 20261202, 10000, 10, 0.10

# Paper Table 4, ARQMath-3 Task 2 columns: (team, primary, nDCG', MAP', P'@10), and the run file for each row.
TABLE4 = {
    "Tangent-S": ("organizers", True, 0.540, 0.336, 0.511, "Baseline-task2-TangentS-auto-math-p.tsv"),
    "fusion_alph05": ("approach0", True, 0.720, 0.568, 0.688, "approach0-task2-fusion_alpha05-manual-both-P.tsv"),
    "fusion_alph03": ("approach0", False, 0.720, 0.565, 0.665, "approach0-task2-fusion_alpha03-manual-both-A.tsv"),
    "fusion_alph02": ("approach0", False, 0.715, 0.558, 0.659, "approach0-task2-fusion_alpha02-manual-both-A.tsv"),
    "a0": ("approach0", False, 0.639, 0.501, 0.615, "approach0-task2-a0-manual-math-A.tsv"),
    "fusion02_ctx": ("approach0", False, 0.631, 0.490, 0.611, "approach0-task2-fusion02_ctx-auto-both-A.tsv"),
    "TangentCFT2ED": ("DPRL", True, 0.694, 0.480, 0.611, "DPRL-Task2-CFTED-auto-math-P.tsv"),
    "TangentCFT2": ("DPRL", False, 0.641, 0.419, 0.534, "DPRL-Task2-CFT-auto-math-A.tsv"),
    "T-CFT2TED+MathAMR": ("DPRL", False, 0.640, 0.388, 0.478, "DPRL-Task2-RRAMRCFTED-auto-both-A.tsv"),
    "LTR": ("DPRL", False, 0.575, 0.377, 0.566, "DPRL-Task2-LTR-auto-math-A.tsv"),
    "MathAMR": ("DPRL", False, 0.316, 0.160, 0.253, "DPRL-Task2-MathAMR-auto-both-A.tsv"),
    "latex_L8_a040": ("MathDowsers", False, 0.640, 0.451, 0.549, "MathDowsers-task2-latex_L8_a040-auto-math-A.tsv"),
    "latex_L8_a035": ("MathDowsers", False, 0.640, 0.450, 0.549, "MathDowsers-task2-latex_L8_a035-auto-math-A.tsv"),
    "L8": ("MathDowsers", True, 0.633, 0.445, 0.549, "MathDowsers-task2-L8-auto-math-P.tsv"),
    "xy7o4": ("XYPhoc", False, 0.472, 0.309, 0.563, "XYPhoc-task2-xy7o4-auto-math-a-2022.tsv"),
    "xy5": ("XYPhoc", False, 0.369, 0.211, 0.518, "XYPhoc-task2-xy5-auto-math-a-2022.tsv"),
    "xy5IDF": ("XYPhoc", True, 0.322, 0.180, 0.461, "XYPhoc-task2-xy5IDF-auto-math-a-2022.tsv"),
    "formulaL": ("JU_NITS", True, 0.161, 0.059, 0.125, "JU_NITS-task2-formulaL-auto-formula-P.tsv"),
    "formulaO": ("JU_NITS", False, 0.016, 0.008, 0.001, "JU_NITS-task2-formulaO-auto-formula-A.tsv"),
    "formulaS": ("JU_NITS", False, 0.000, 0.000, 0.000, "JU_NITS-task2-formulaS-auto-formula-A.tsv"),
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_qrels(path):
    q = {}
    with open(path) as f:
        for line in f:
            p = line.split()
            if len(p) == 4:
                q.setdefault(p[0], {})[p[2]] = int(p[3])
    return q


def read_run(path):
    rows = {}
    with open(path) as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) < 5:
                p = line.split()
            if len(p) >= 5:
                rows.setdefault(p[0], []).append((p[1], float(p[4])))
    return rows


def visual_map(zip_path, wanted):
    vmap, conflicts = {}, 0
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            with z.open(info) as f:
                header = f.readline().decode().rstrip("\r\n").split("\t")
                i_id, i_vid = header.index("id"), header.index("visual_id")
                for raw in f:
                    p = raw.decode("utf-8", "replace").split("\t")
                    if len(p) > i_vid and p[i_id] in wanted:
                        if p[i_id] in vmap and vmap[p[i_id]] != p[i_vid]:
                            conflicts += 1
                        vmap.setdefault(p[i_id], p[i_vid])
    return vmap, conflicts


def lists_for_run(rows, vmap, qrels):
    """Per topic: the full list in dedup order (for rank windows), and the full and judged-only lists in trec_eval order."""
    full, prime, dedup, missing = {}, {}, {}, 0
    for topic, items in rows.items():
        seen, kept = set(), []
        for fid, score in sorted(items, key=lambda x: -x[1]):
            vid = vmap.get(fid)
            if vid is None:
                missing += 1
                continue
            if vid not in seen:
                seen.add(vid)
                kept.append((vid, score))
        dedup[topic] = [v for v, _ in kept]
        # trec_eval ranks by score, ties broken by descending document id
        kept.sort(key=lambda x: x[0], reverse=True)
        kept.sort(key=lambda x: -x[1])
        judged = qrels.get(topic, {})
        full[topic] = [v for v, _ in kept]
        prime[topic] = [v for v, _ in kept if v in judged]
    return full, prime, dedup, missing


def ndcg(ranked, judged):
    ideal = sorted((g for g in judged.values() if g > 0), reverse=True)
    idcg = sum(g / math.log2(i + 2) for i, g in enumerate(ideal))
    dcg = sum(judged.get(v, 0) / math.log2(i + 2) for i, v in enumerate(ranked))
    return dcg / idcg if idcg > 0 else 0.0


def ap_p10(ranked, judged):
    rel = {v for v, g in judged.items() if g >= 2}
    hits, total = 0, 0.0
    for i, v in enumerate(ranked):
        if v in rel:
            hits += 1
            total += hits / (i + 1)
    ap = total / len(rel) if rel else 0.0
    return ap, sum(1 for v in ranked[:10] if v in rel) / 10


def judged_fraction(ranked, judged, lo, hi):
    """Share of judged items among the ranks of the window that the list reaches; None if the list ends before lo."""
    window = ranked[lo - 1:hi]
    return sum(1 for v in window if v in judged) / len(window) if window else None


def share(p, z, topics):
    sp = sum(p[t] for t in topics)
    return 1 - sum(z[t] for t in topics) / sp if sp else float("nan")


def mean_judged(j, topics):
    vals = [j[t] for t in topics if j[t] is not None]
    return sum(vals) / len(vals) if vals else float("nan")


def team_d(per, teams, topics):
    contrasts = {}
    for name, (prim, alts) in teams.items():
        s_alt = sum(share(per[a]["p"], per[a]["z"], topics) for a in alts) / len(alts)
        contrasts[name] = s_alt - share(per[prim]["p"], per[prim]["z"], topics)
    return sum(contrasts.values()) / len(contrasts), contrasts


def mech(per, teams, topics):
    dj = []
    for key in ("j16", "j26"):
        vals = []
        for prim, alts in teams.values():
            alt = sum(mean_judged(per[a][key], topics) for a in alts) / len(alts)
            vals.append(mean_judged(per[prim][key], topics) - alt)
        dj.append(sum(vals) / len(vals))
    return dj[0], dj[1], dj[0] - dj[1]


def pct(vals):
    vals = sorted(vals)
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def verdict(d, lo, hi, tie=0.01):
    if hi < 0:
        return "reversed"
    if lo >= -tie and hi <= tie:
        return "tie"
    if lo > 0 and d >= 0.05:
        return "supported, material"
    if lo > 0:
        return "supported, below the 0.05 threshold"
    return "inconclusive"


def kendall_tau_b(x, y):
    conc = disc = tx = ty = 0
    n = len(x)
    for i in range(n):
        for j in range(i + 1, n):
            a, b = x[i] - x[j], y[i] - y[j]
            if a == 0 and b == 0:
                continue
            if a == 0:
                tx += 1
            elif b == 0:
                ty += 1
            elif (a > 0) == (b > 0):
                conc += 1
            else:
                disc += 1
    return (conc - disc) / math.sqrt((conc + disc + tx) * (conc + disc + ty))


def recompute(data):
    qrels = read_qrels(os.path.join(data, "qrel_task2_2022_official.tsv"))
    topics = sorted(qrels)
    dev = topics[::4]
    rest = [t for t in topics if t not in set(dev)]
    cohort = random.Random(SEED).sample(rest, 25)
    runs = {row: read_run(os.path.join(data, "runs", v[5])) for row, v in TABLE4.items()}
    wanted = {fid for rows in runs.values() for items in rows.values() for fid, _ in items}
    vmap, conflicts = visual_map(os.path.join(data, "latex_representation_v3.zip"), wanted)
    per, table4 = {}, {}
    for row, rows in runs.items():
        full, prime, dedup, missing = lists_for_run(rows, vmap, qrels)
        scored = [t for t in topics if prime.get(t)]
        m = [ap_p10(prime[t], qrels[t]) for t in scored]
        nd = [ndcg(prime[t], qrels[t]) for t in scored]
        table4[row] = {"ours": [sum(nd) / len(nd), sum(a for a, _ in m) / len(m), sum(p for _, p in m) / len(m)],
                       "topics": len(scored), "missing": missing}
        per[row] = {"p": {t: ndcg(prime.get(t, []), qrels[t]) for t in topics},
                    "z": {t: ndcg(full.get(t, []), qrels[t]) for t in topics},
                    "j16": {t: judged_fraction(dedup.get(t, []), qrels[t], 16, 25) for t in topics},
                    "j26": {t: judged_fraction(dedup.get(t, []), qrels[t], 26, 50) for t in topics}}
    return {"qrels": qrels, "topics": topics, "dev": dev, "cohort": cohort, "per": per, "table4": table4,
            "vmap_size": len(vmap), "conflicts": conflicts, "n_judgments": sum(len(v) for v in qrels.values())}


def teams_from_table4(require_p_file=True):
    """PROTOCOL.md team rule: a primary marked by "-P" in its file name and alternates with Table 4 nDCG' of 0.05 or more."""
    teams = {}
    for team in sorted({v[0] for v in TABLE4.values()} - {"organizers"}):
        rows = [r for r, v in TABLE4.items() if v[0] == team]
        prim = [r for r in rows if TABLE4[r][1]]
        alts = [r for r in rows if not TABLE4[r][1] and TABLE4[r][2] >= 0.05]
        p_file = any(TABLE4[r][5].endswith("-P.tsv") for r in prim)
        if len(prim) == 1 and alts and (p_file or not require_p_file):
            teams[team] = (prim[0], alts)
    return teams


def expected(rc):
    """The record the validator expects, from its own recomputation."""
    per, cohort = rc["per"], rc["cohort"]
    teams, teams4 = teams_from_table4(), teams_from_table4(False)
    d, contrasts = team_d(per, teams, cohort)
    d4, contrasts4 = team_d(per, teams4, cohort)
    m16, m26, mc = mech(per, teams, cohort)
    rng, boots, mboots, boots4 = random.Random(SEED), [], [], []
    for _ in range(N_BOOT):
        s = [rng.choice(cohort) for _ in cohort]
        boots.append(team_d(per, teams, s)[0])
        mboots.append(mech(per, teams, s)[2])
        boots4.append(team_d(per, teams4, s)[0])
    ci, mci, ci4 = pct(boots), pct(mboots), pct(boots4)
    se = (sum((b - sum(boots) / N_BOOT) ** 2 for b in boots) / (N_BOOT - 1)) ** 0.5
    discordant = sum(1 for t in cohort if any(
        abs(sum(per[a]["p"][t] - per[a]["z"][t] for a in alts) / len(alts) - (per[p]["p"][t] - per[p]["z"][t])) > 1e-12
        for p, alts in teams.values()))
    pair = {}
    for a, b in (("fusion_alph05", "TangentCFT2ED"), ("TangentCFT2ED", "Tangent-S")):
        diffs = [per[a]["p"][t] - per[b]["p"][t] for t in cohort]
        r2 = random.Random(SEED)
        pb = [sum(r2.choice(diffs) for _ in diffs) / len(diffs) for _ in range(N_BOOT)]
        pair[f"{a} > {b}"] = (sum(diffs) / len(diffs), pct(pb))
    rows = list(TABLE4)
    tau = kendall_tau_b([sum(per[r]["p"][t] for t in cohort) / 25 for r in rows],
                        [sum(per[r]["z"][t] for t in cohort) / 25 for r in rows])
    return {"teams": teams, "D": d, "contrasts": contrasts, "ci": ci, "se": se, "discordant": discordant,
            "mech": (m16, m26, mc), "mci": mci, "D4": d4, "contrasts4": contrasts4, "ci4": ci4, "pair": pair,
            "tau": tau, "call": verdict(d, *ci) if discordant >= FLOOR else "inconclusive (discordant floor not met)",
            "call_v2": verdict(d, *ci, tie=0.03)}


def compare(rec, rc, ex):
    """Checks of one extension record against the recomputation; returns a list of {name, ok, detail}."""
    checks = []

    def chk(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    def near(a, b, tol):
        return isinstance(a, (int, float)) and abs(a - b) <= tol

    r4 = 0.00005 + 1e-9  # values in the record are rounded to 4 places
    f = {row: v[5] for row, v in TABLE4.items()}
    p, sec = rec.get("primary", {}), rec.get("secondary", {})
    chk("cohort is the seeded sample of non-development topics, listed sorted by id",
        set(rec.get("cohort_topics", [])) == set(rc["cohort"]) and rec.get("cohort_topics") == sorted(rec.get("cohort_topics", [])))
    chk("cohort size 25 and n_cohort field", len(rec.get("cohort_topics", [])) == 25 == rec.get("n_cohort"))
    chk("cohort disjoint from the 19 development topics", not set(rec.get("cohort_topics", [])) & set(rc["dev"]) and len(rc["dev"]) == 19)
    chk("76 assessed topics and 11,538 judgments in the qrels", len(rc["topics"]) == 76 and rc["n_judgments"] == 11538,
        f"{len(rc['topics'])} topics, {rc['n_judgments']} judgments")
    chk("teams follow the protocol rule", rec.get("teams") == sorted(ex["teams"], key=list(rec.get("teams", [])).index)
        if set(rec.get("teams", [])) == set(ex["teams"]) else False, str({k: v[0] for k, v in ex["teams"].items()}))
    chk("seed and resample count", rec.get("seed") == SEED and rec.get("n_boot") == N_BOOT)
    chk("primary D recomputed", near(p.get("D"), ex["D"], r4), f"record {p.get('D')}, recomputed {ex['D']:.6f}")
    for team, v in ex["contrasts"].items():
        chk(f"team contrast {team}", near(p.get("per_team", {}).get(team), v, r4), f"recomputed {v:.6f}")
    chk("identity: D is the mean of the team contrasts", near(p.get("D"), sum(p.get("per_team", {}).values()) / max(len(p.get("per_team", {})), 1), 0.0001))
    chk("D interval within 0.001 of an independent bootstrap", all(near(a, b, 0.001) for a, b in zip(p.get("ci95", [None, None]), ex["ci"])),
        f"record {p.get('ci95')}, recomputed {[round(x, 4) for x in ex['ci']]}")
    chk("D standard error within 0.0005", near(p.get("se"), ex["se"], 0.0005), f"recomputed {ex['se']:.4f}")
    chk("discordant topics recomputed", p.get("discordant_topics") == ex["discordant"], f"recomputed {ex['discordant']} of 25")
    chk("identity: discordant floor flag", p.get("discordant_floor_met") == (p.get("discordant_topics", 0) >= FLOOR))
    ci = p.get("ci95", [0, 0])
    rule_call = verdict(p.get("D", 0), *ci) if p.get("discordant_topics", 0) >= FLOOR else "inconclusive (discordant floor not met)"
    chk("primary call follows the protocol rule on the recorded numbers", p.get("call") == rule_call == ex["call"], f"recomputed {ex['call']}")
    m = rec.get("mechanism", {})
    for key, v in zip(("dJ_16_25", "dJ_26_50", "contrast"), ex["mech"]):
        chk(f"mechanism {key}", near(m.get(key), v, r4), f"recomputed {v:.6f}")
    chk("identity: contrast is dJ_16_25 minus dJ_26_50", near(m.get("contrast"), m.get("dJ_16_25", 0) - m.get("dJ_26_50", 0), 0.0001))
    chk("mechanism interval within 0.005 of an independent bootstrap", all(near(a, b, 0.005) for a, b in zip(m.get("contrast_ci95", [None, None]), ex["mci"])),
        f"recomputed {[round(x, 4) for x in ex['mci']]}")
    chk("pool-depth signature flag", m.get("pool_depth_signature") == (m.get("contrast_ci95", [0])[0] > MECH_MIN) == (ex["mci"][0] > MECH_MIN))
    chk("earlier-rule call", sec.get("earlier_rule_call") == ex["call_v2"], f"recomputed {ex['call_v2']}")
    x = sec.get("with_xyphoc", {})
    chk("D with XYPhoc", near(x.get("D"), ex["D4"], r4), f"recomputed {ex['D4']:.6f}")
    chk("XYPhoc contrast", near(x.get("per_team", {}).get("XYPhoc"), ex["contrasts4"]["XYPhoc"], r4), f"recomputed {ex['contrasts4']['XYPhoc']:.6f}")
    chk("D with XYPhoc interval within 0.001", all(near(a, b, 0.001) for a, b in zip(x.get("ci95", [None, None]), ex["ci4"])),
        f"recomputed {[round(v, 4) for v in ex['ci4']]}")
    per, cohort = rc["per"], rc["cohort"]
    bad = [r for r in TABLE4 if not near(sec.get("per_run_share", {}).get(f[r]), share(per[r]["p"], per[r]["z"], cohort), r4)]
    chk("per-run share S, 20 runs", not bad and len(sec.get("per_run_share", {})) == 20, f"mismatched: {bad}")
    for key, rk in (("per_run_judged_16_25", "j16"), ("per_run_judged_26_50", "j26")):
        bad = [r for r in TABLE4 if not near(sec.get(key, {}).get(f[r]), mean_judged(per[r][rk], cohort), r4)]
        chk(f"{key}, 20 runs", not bad and len(sec.get(key, {})) == 20, f"mismatched: {bad}")
    for name, (md, pci) in ex["pair"].items():
        o = sec.get("paper_ordering_on_cohort", {}).get(name, {})
        chk(f"paired difference {name}", near(o.get("mean_diff"), md, r4) and all(near(a, b, 0.002) for a, b in zip(o.get("ci95", [None, None]), pci)),
            f"recomputed {md:.4f}, interval {[round(v, 4) for v in pci]}")
    chk("Kendall tau-b, nDCG' order against nDCG0 order", near(sec.get("kendall_tau_ndcg_prime_vs_ndcg0", {}).get("tau"), ex["tau"], r4), f"recomputed {ex['tau']:.4f}")
    t4, n_ok, bad = sec.get("table4_all_76_topics", {}), 0, []
    for row, v in TABLE4.items():
        ours, got = rc["table4"][row]["ours"], t4.get(row, {})
        ok_paper = all(abs(o - r) <= 0.001 for o, r in zip(ours, v[2:5]))
        n_ok += ok_paper
        same = (got.get("file") == v[5] and list(got.get("reported", [])) == list(v[2:5])
                and all(near(a, b, 0.0000005 + 1e-9) for a, b in zip(got.get("ours", []), ours))
                and got.get("within_0.001") == ok_paper and got.get("topics") == rc["table4"][row]["topics"]
                and got.get("missing_formula_ids") == rc["table4"][row]["missing"])
        if not same:
            bad.append(row)
    chk("Table 4 rows: file, reported values, ours to 6 places, topics, flags", not bad and len(t4) == 20, f"mismatched rows: {bad}")
    chk("Table 4 numbers within 0.001 of the paper, recomputed", n_ok == 20, f"{n_ok} of 20 rows (60 numbers)")
    chk("identity: table4_within_0.001 count", sec.get("table4_within_0.001") == sum(bool(v.get("within_0.001")) for v in t4.values()) == n_ok)
    chk("visual id conflicts", rec.get("visual_id_conflicts") == rc["conflicts"], f"recomputed {rc['conflicts']}")
    return checks


def corruptions(rec):
    """Planted corruptions of the record; each must make at least one check fail."""
    out = []

    def add(name, fn):
        c = copy.deepcopy(rec)
        fn(c)
        out.append((name, c))

    def swap_cohort(c):
        c["cohort_topics"][0], c["cohort_topics"][1] = c["cohort_topics"][1], c["cohort_topics"][0]

    def swap_shares(c):
        s = c["secondary"]["per_run_share"]
        k = sorted(s)
        s[k[0]], s[k[1]] = s[k[1]], s[k[0]]

    def member_dev(c):
        c["cohort_topics"][3] = "B.301" if "B.301" not in c["cohort_topics"] else "B.305"

    def member_team(c):
        c["teams"] = c["teams"][:2] + ["XYPhoc"]

    def flip_call(c):
        c["primary"]["call"] = "supported, material"

    def flip_sig(c):
        c["mechanism"]["pool_depth_signature"] = not c["mechanism"]["pool_depth_signature"]

    def flip_t4(c):
        c["secondary"]["table4_all_76_topics"]["formulaO"]["within_0.001"] = False

    add("reorder: swap two cohort topics", swap_cohort)
    add("reorder: swap two runs' shares", swap_shares)
    add("score change: D plus 0.001", lambda c: c["primary"].update(D=round(c["primary"]["D"] + 0.001, 4)))
    add("score change: one Table 4 nDCG' plus 0.0005", lambda c: c["secondary"]["table4_all_76_topics"]["L8"]["ours"].__setitem__(0, c["secondary"]["table4_all_76_topics"]["L8"]["ours"][0] + 0.0005))
    add("score change: mechanism dJ_16_25 minus 0.01", lambda c: c["mechanism"].update(dJ_16_25=round(c["mechanism"]["dJ_16_25"] - 0.01, 4)))
    add("membership change: a development topic in the cohort", member_dev)
    add("membership change: XYPhoc swapped into the teams", member_team)
    add("label flip: primary call", flip_call)
    add("label flip: pool-depth signature", flip_sig)
    add("label flip: one Table 4 within_0.001 flag", flip_t4)
    return out


def main():
    data, rec_path = sys.argv[1], sys.argv[2]
    out_path = sys.argv[3] if len(sys.argv) > 3 else None
    with open(rec_path) as fh:
        rec = json.load(fh)
    pins = {}
    with open(os.path.join(PKG, "environment", "inputs.sha256")) as fh:
        for line in fh:
            if line.strip():
                digest, rel = line.rstrip("\n").split("  ", 1)
                pins[rel] = digest
    actual = {rel: sha256(os.path.join(data, rel)) for rel in pins}
    rc = recompute(data)
    ex = expected(rc)
    checks = [{"name": "22 inputs match environment/inputs.sha256", "ok": len(pins) == 22 and actual == pins,
               "detail": f"{sum(actual[k] == v for k, v in pins.items())} of {len(pins)} match"}]
    checks += compare(rec, rc, ex)
    tests = []
    for name, bad in corruptions(rec):
        failed = [c["name"] for c in compare(bad, rc, ex) if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:3]})
    wrong = dict(pins)
    first = sorted(wrong)[0]
    wrong[first] = wrong[first][::-1]
    tests.append({"name": "hash change: one pinned input digest altered", "rejected": wrong != actual, "failed_checks": [first]})
    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {os.path.relpath(rec_path, PKG): sha256(rec_path), "environment/inputs.sha256": sha256(os.path.join(PKG, "environment", "inputs.sha256"))},
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": round(ex["D"], 6), "D_ci95": [round(v, 4) for v in ex["ci"]], "call": ex["call"],
                       "per_team": {k: round(v, 6) for k, v in ex["contrasts"].items()},
                       "mechanism_contrast": round(ex["mech"][2], 6), "mechanism_ci95": [round(v, 4) for v in ex["mci"]],
                       "discordant_topics": ex["discordant"], "visual_ids_mapped": rc["vmap_size"],
                       "table4_rows_within_0.001": sum(all(abs(o - r) <= 0.001 for o, r in zip(rc["table4"][k]["ours"], v[2:5])) for k, v in TABLE4.items())},
        "notes": ["Bootstrap intervals come from this validator's own resampling with the protocol seed, so they are compared within a tolerance, not exactly.",
                  "PROTOCOL.md says topics whose list is shorter than the window are skipped. Read as 'ends before the window's last rank', 4 of 20 runs (xy7o4, xy5, xy5IDF, formulaL) did not match the recorded 26 to 50 fractions; read as 'ends before the window's first rank', with the fraction over the ranks present, all 20 match. The validator uses the second reading. The 13 team runs and the mechanism numbers are the same under both. Table 4 averages over topics with at least one judged item.",
                  "Rank windows are read from the full list in dedup order (stable score sort, ties in file order), as PROTOCOL.md defines the full list. A first draft of this validator used trec_eval's tie order (descending document id) for the windows; that did not reproduce the recorded judged fractions (largest per-run gap 0.096, JU_NITS formulaS) and gave a mechanism contrast of 0.3171 with interval 0.266 to 0.3684, still above the 0.10 threshold."],
    }
    text = json.dumps(record, indent=1) + "\n"
    if out_path:
        with open(out_path, "x") as fh:
            fh.write(text)
    print(json.dumps({"passed": record["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_not_rejected": [t["name"] for t in tests if not t["rejected"]], "recomputed": record["recomputed"]}, indent=1))


if __name__ == "__main__":
    main()
