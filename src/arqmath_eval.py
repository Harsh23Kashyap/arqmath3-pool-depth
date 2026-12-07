"""ARQMath-3 Task 2 scoring: visual-id deduplication, prime measures, and the unjudged-as-zero variant.

Reimplements the organizers' two-step pipeline from its description (paper section 5.5 and the
behavior of their scripts): sort each topic's formula instances by score, keep the first instance
of each visual id, keep visual ids judged for the topic, then score with trec_eval semantics.
"""
import csv
import io
import zipfile

import pytrec_eval

TEAMS = {
    "approach0": {
        "primary": "approach0-task2-fusion_alpha05-manual-both-P.tsv",
        "alternates": [
            "approach0-task2-fusion_alpha03-manual-both-A.tsv",
            "approach0-task2-fusion_alpha02-manual-both-A.tsv",
            "approach0-task2-a0-manual-math-A.tsv",
            "approach0-task2-fusion02_ctx-auto-both-A.tsv",
        ],
    },
    "DPRL": {
        "primary": "DPRL-Task2-CFTED-auto-math-P.tsv",
        "alternates": [
            "DPRL-Task2-CFT-auto-math-A.tsv",
            "DPRL-Task2-RRAMRCFTED-auto-both-A.tsv",
            "DPRL-Task2-LTR-auto-math-A.tsv",
            "DPRL-Task2-MathAMR-auto-both-A.tsv",
        ],
    },
    "MathDowsers": {
        "primary": "MathDowsers-task2-L8-auto-math-P.tsv",
        "alternates": [
            "MathDowsers-task2-latex_L8_a040-auto-math-A.tsv",
            "MathDowsers-task2-latex_L8_a035-auto-math-A.tsv",
        ],
    },
    "XYPhoc": {
        "primary": "XYPhoc-task2-xy5IDF-auto-math-a-2022.tsv",
        "alternates": [
            "XYPhoc-task2-xy7o4-auto-math-a-2022.tsv",
            "XYPhoc-task2-xy5-auto-math-a-2022.tsv",
        ],
    },
    "JU_NITS": {
        "primary": "JU_NITS-task2-formulaL-auto-formula-P.tsv",
        "alternates": [
            "JU_NITS-task2-formulaO-auto-formula-A.tsv",
            "JU_NITS-task2-formulaS-auto-formula-A.tsv",
        ],
    },
}
BASELINE_RUN = "Baseline-task2-TangentS-auto-math-p.tsv"

# Table 4 row name -> run file. XYPhoc primary follows Table 4; all three XYPhoc file names say "a".
TABLE4_ROWS = {
    "Tangent-S": BASELINE_RUN,
    "fusion_alph05": "approach0-task2-fusion_alpha05-manual-both-P.tsv",
    "fusion_alph03": "approach0-task2-fusion_alpha03-manual-both-A.tsv",
    "fusion_alph02": "approach0-task2-fusion_alpha02-manual-both-A.tsv",
    "a0": "approach0-task2-a0-manual-math-A.tsv",
    "fusion02_ctx": "approach0-task2-fusion02_ctx-auto-both-A.tsv",
    "TangentCFT2ED": "DPRL-Task2-CFTED-auto-math-P.tsv",
    "TangentCFT2": "DPRL-Task2-CFT-auto-math-A.tsv",
    "T-CFT2TED+MathAMR": "DPRL-Task2-RRAMRCFTED-auto-both-A.tsv",
    "LTR": "DPRL-Task2-LTR-auto-math-A.tsv",
    "MathAMR": "DPRL-Task2-MathAMR-auto-both-A.tsv",
    "latex_L8_a040": "MathDowsers-task2-latex_L8_a040-auto-math-A.tsv",
    "latex_L8_a035": "MathDowsers-task2-latex_L8_a035-auto-math-A.tsv",
    "L8": "MathDowsers-task2-L8-auto-math-P.tsv",
    "xy7o4": "XYPhoc-task2-xy7o4-auto-math-a-2022.tsv",
    "xy5": "XYPhoc-task2-xy5-auto-math-a-2022.tsv",
    "xy5IDF": "XYPhoc-task2-xy5IDF-auto-math-a-2022.tsv",
    "formulaL": "JU_NITS-task2-formulaL-auto-formula-P.tsv",
    "formulaO": "JU_NITS-task2-formulaO-auto-formula-A.tsv",
    "formulaS": "JU_NITS-task2-formulaS-auto-formula-A.tsv",
}


def read_qrels(path):
    qrels = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.reader(f, delimiter="\t"):
            if row:
                qrels.setdefault(row[0], {})[str(int(row[2]))] = int(row[3])
    return qrels


def read_run(path):
    """{topic: {formula_id: score}} in first-seen order; a repeated id keeps its first position and last score."""
    run = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.reader(f, delimiter="\t"):
            if row:
                run.setdefault(row[0], {})[int(row[1])] = float(row[4])
    return run


def run_formula_ids(paths):
    ids = set()
    for p in paths:
        for topic in read_run(p).values():
            ids.update(topic)
    return ids


def load_visual_map(zip_path, needed):
    """formula_id -> visual id (column 6) for ids in `needed`; one streaming pass over the zipped TSV files.

    Returns (map, conflicts) where conflicts counts ids seen with two different visual ids (later file wins).
    """
    vmap, conflicts = {}, 0
    with zipfile.ZipFile(zip_path) as z:
        for name in z.namelist():
            if not name.endswith(".tsv"):
                continue
            with z.open(name) as raw:
                reader = csv.reader(io.TextIOWrapper(raw, encoding="utf-8", newline=""), delimiter="\t")
                next(reader, None)
                for row in reader:
                    fid = int(row[0])
                    if fid in needed:
                        vid = str(int(row[6]))
                        if fid in vmap and vmap[fid] != vid:
                            conflicts += 1
                        vmap[fid] = vid
    return vmap, conflicts


def dedup(topic_run, vmap):
    """Ordered [(visual_id, score)] keeping the first instance of each visual id in score order.

    Python's sort is stable, so equal scores keep file order, as in the organizers' script.
    Returns (items, missing) where missing counts formula ids absent from the index.
    """
    seen, items, missing = set(), [], 0
    for fid, score in sorted(topic_run.items(), key=lambda kv: kv[1], reverse=True):
        vid = vmap.get(fid)
        if vid is None:
            missing += 1
            continue
        if vid not in seen:
            seen.add(vid)
            items.append((vid, score))
    return items, missing


def build_lists(run, vmap, qrels):
    """Per qrels topic: (full deduplicated list, prime list restricted to judged visual ids)."""
    full, prime, missing = {}, {}, 0
    for topic, topic_run in run.items():
        if topic not in qrels:
            continue
        items, miss = dedup(topic_run, vmap)
        missing += miss
        full[topic] = items
        prime[topic] = [(v, s) for v, s in items if v in qrels[topic]]
    return full, prime, missing


def _as_trec(lists):
    # Topics with no items are left out: trec_eval never sees a topic the prime file has no rows for.
    return {t: {v: s for v, s in items} for t, items in lists.items() if items}


def per_topic(qrels, lists, measures, relevance_level=1):
    ev = pytrec_eval.RelevanceEvaluator(qrels, set(measures), relevance_level=relevance_level)
    return ev.evaluate(_as_trec(lists))


def prime_measures(qrels, prime):
    """Table 4 measures, averaged over the topics present in both run and qrels (trec_eval without -c)."""
    nd = per_topic(qrels, prime, {"ndcg"})
    l2 = per_topic(qrels, prime, {"map", "P_10"}, relevance_level=2)
    n = len(nd)
    return {
        "ndcg_prime": sum(v["ndcg"] for v in nd.values()) / n if n else 0.0,
        "map_prime": sum(v["map"] for v in l2.values()) / n if n else 0.0,
        "p10_prime": sum(v["P_10"] for v in l2.values()) / n if n else 0.0,
        "topics": n,
    }


def topic_ndcg(qrels, lists, topics):
    """Per-topic nDCG over `topics`; a topic with no retrieved items scores 0."""
    res = per_topic(qrels, lists, {"ndcg"})
    return {t: res[t]["ndcg"] if t in res else 0.0 for t in topics}


def condensation_gap(qrels, full, prime, topics):
    """g(t) = nDCG'(t) - nDCG0(t), where nDCG0 keeps unjudged visual ids in place with gain 0."""
    nd_prime = topic_ndcg(qrels, prime, topics)
    nd_zero = topic_ndcg(qrels, full, topics)
    return {t: nd_prime[t] - nd_zero[t] for t in topics}, nd_prime, nd_zero


def judged_fraction(full, qrels, topics, lo, hi):
    """Fraction of deduplicated ranks lo..hi (1-based, inclusive) that are judged, per topic; None if the list is shorter than lo."""
    out = {}
    for t in topics:
        window = full.get(t, [])[lo - 1:hi]
        out[t] = (sum(1 for v, _ in window if v in qrels.get(t, {})) / len(window)) if window else None
    return out
