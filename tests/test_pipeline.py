import json
import os
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import arqmath_eval as ae  # noqa: E402
import endpoint as ep  # noqa: E402
import split  # noqa: E402


def write(path, rows):
    with open(path, "w") as f:
        f.write("\n".join("\t".join(map(str, r)) for r in rows) + "\n")


def test_read_run_repeated_id_keeps_first_position_and_last_score(tmp_path):
    p = tmp_path / "run.tsv"
    write(p, [("B.1", 10, 1, 1, 5.0, "x"), ("B.1", 11, 1, 2, 4.0, "x"), ("B.1", 10, 1, 3, 1.0, "x")])
    assert list(ae.read_run(p)["B.1"].items()) == [(10, 1.0), (11, 4.0)]


def test_dedup_score_order_first_instance_stable_ties_and_missing():
    topic = {1: 2.0, 2: 3.0, 3: 3.0, 4: 1.0, 5: 9.0}
    vmap = {1: "7", 2: "8", 3: "7", 4: "9"}
    items, missing = ae.dedup(topic, vmap)
    # 5 is missing; 2 and 3 tie at 3.0 and keep file order; 3 claims visual id 7 before 1 does
    assert items == [("8", 3.0), ("7", 3.0), ("9", 1.0)]
    assert missing == 1


def test_scorer_breaks_ties_by_descending_document_id():
    qrels = {"q": {"10": 1, "9": 0}}
    res = ae.per_topic(qrels, {"q": [("10", 1.0), ("9", 1.0)]}, {"P_1"})
    assert res["q"]["P_1"] == 0.0


def test_gap_is_zero_when_all_judged_and_positive_with_unjudged():
    qrels = {"q": {"a": 3, "b": 0}}
    full = {"q": [("u", 5.0), ("a", 4.0), ("b", 3.0)]}
    prime = {"q": [("a", 4.0), ("b", 3.0)]}
    gap, nd_p, nd_0 = ae.condensation_gap(qrels, full, prime, ["q"])
    assert nd_p["q"] == pytest.approx(1.0)
    assert gap["q"] > 0
    gap2, _, _ = ae.condensation_gap(qrels, prime, prime, ["q"])
    assert gap2["q"] == pytest.approx(0.0)


def test_prime_measures_skip_topics_with_no_judged_items():
    qrels = {"q1": {"a": 3}, "q2": {"b": 3}}
    m = ae.prime_measures(qrels, {"q1": [("a", 1.0)], "q2": []})
    assert m["topics"] == 1 and m["ndcg_prime"] == pytest.approx(1.0)


def test_split_is_fixed_and_disjoint():
    qrels = {f"B.{i}": {} for i in range(301, 377)}
    dev, rest = split.split_topics(qrels)
    cohort = split.cohort_topics(qrels)
    assert len(dev) == 19 and len(rest) == 57 and len(cohort) == 25
    assert not set(dev) & set(cohort)
    assert cohort == split.cohort_topics(qrels)


def test_judged_fraction_window():
    qrels = {"q": {"a": 1, "c": 0}}
    full = {"q": [("a", 3.0), ("b", 2.0), ("c", 1.0)]}
    assert ae.judged_fraction(full, qrels, ["q"], 1, 2)["q"] == 0.5
    assert ae.judged_fraction(full, qrels, ["q"], 5, 6)["q"] is None


def test_eligible_teams_rule():
    teams = ep.eligible_teams()
    assert set(teams) == {"approach0", "DPRL", "MathDowsers"}
    assert "XYPhoc" in ep.eligible_teams(require_p_file=False)
    assert "JU_NITS" not in ep.eligible_teams(require_p_file=False)


def test_verdict_precedence():
    assert ep.verdict(-0.02, (-0.03, -0.011)) == "reversed"
    assert ep.verdict(0.003, (-0.005, 0.009)) == "tie"
    assert ep.verdict(0.06, (0.04, 0.08)) == "supported, material"
    assert ep.verdict(0.027, (0.019, 0.035)) == "supported, below the 0.05 threshold"
    assert ep.verdict(0.01, (-0.02, 0.04)) == "inconclusive"


def test_runner_refuses_without_seal_and_on_existing_output(tmp_path):
    import run_extension as rx
    pkg = tmp_path / "pkg"
    (pkg / "environment").mkdir(parents=True)
    (pkg / "environment" / "inputs.sha256").write_text("")
    assert rx.check_ready(str(pkg), str(tmp_path), str(pkg / "out"))[0].startswith("no seal")
    (pkg / "results").mkdir()
    (pkg / "PROTOCOL.md").write_text("x")
    from prt.integrity import seal
    seal(str(pkg), ["PROTOCOL.md"])
    (pkg / "out").mkdir()
    problems = rx.check_ready(str(pkg), str(tmp_path), str(pkg / "out"))
    assert any("refusing to overwrite" in p for p in problems)
    (pkg / "PROTOCOL.md").write_text("changed")
    assert any(p.startswith("changed: PROTOCOL.md") for p in rx.check_ready(str(pkg), str(tmp_path), str(pkg / "out2")))


def test_runner_flags_changed_input(tmp_path):
    import run_extension as rx
    pkg = tmp_path / "pkg"
    (pkg / "environment").mkdir(parents=True)
    (pkg / "results").mkdir()
    data = tmp_path / "data"
    data.mkdir()
    (data / "f.tsv").write_text("a")
    (pkg / "environment" / "inputs.sha256").write_text("0" * 64 + "  f.tsv\n")
    (pkg / "PROTOCOL.md").write_text("x")
    from prt.integrity import seal
    seal(str(pkg), ["PROTOCOL.md"])
    assert rx.check_ready(str(pkg), str(data), str(pkg / "out")) == ["input changed: f.tsv"]


def test_baseline_record_matches_table4():
    path = os.path.join(PKG, "results", "baseline", "baseline.json")
    if not os.path.exists(path):
        pytest.skip("baseline not run")
    rec = json.load(open(path))
    assert rec["all_within_tolerance"] and rec["ordering_matches"]


def test_runner_end_to_end_on_synthetic_data(tmp_path, monkeypatch):
    import random
    import zipfile
    import run_extension as rx
    rng = random.Random(1)
    data = tmp_path / "data"
    (data / "runs").mkdir(parents=True)
    topics = [f"B.{i}" for i in range(301, 377)]
    write(data / "qrel_task2_2022_official.tsv", [(t, 0, v, v % 4) for t in topics for v in range(1, 31)])
    for fname in ae.TABLE4_ROWS.values():
        rows = []
        for t in topics:
            fids = list(range(1, 61))
            rng.shuffle(fids)
            rows += [(t, f, 0, r + 1, 100.0 - r, "x") for r, f in enumerate(fids)]
        write(data / "runs" / fname, rows)
    with zipfile.ZipFile(data / "latex_representation_v3.zip", "w") as z:
        body = "id\tpost_id\tthread_id\ttype\tcomment_id\told_visual_id\tvisual_id\tissue\tformula\n"
        body += "".join(f"{f}\t0\t0\tq\t\t{f}\t{f}\t\tx\n" for f in range(1, 61))
        z.writestr("latex_representation_v3/1.tsv", body)
    monkeypatch.setattr(rx, "PKG", str(tmp_path))
    monkeypatch.setattr(rx, "N_BOOT", 200)
    monkeypatch.setattr(rx, "check_ready", lambda pkg, d, out: [])
    monkeypatch.setattr(sys, "argv", ["run_extension.py", str(data), "smoke"])
    rx.main()
    rec = json.load(open(tmp_path / "results" / "extension" / "smoke" / "extension.json"))
    assert rec["n_cohort"] == 25 and rec["teams"] == ["approach0", "DPRL", "MathDowsers"]
    assert rec["secondary"]["table4_all_76_topics"]["L8"]["topics"] == 76
    with pytest.raises(FileExistsError):
        rx.main()
